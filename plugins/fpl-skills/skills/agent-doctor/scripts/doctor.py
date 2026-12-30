#!/usr/bin/env python3
"""Read-only diagnostics for agent skill installations.

This tool inventories skill metadata and sizes. It never executes discovered
skills, and optional external checks run only when explicitly requested.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional, Sequence
from urllib.parse import unquote

CODEX_CONTEXT_LIMIT = 32 * 1024
COMMAND_TIMEOUT = 30
_VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")


@dataclass(frozen=True)
class SkillCopy:
    name: str
    path: Path
    digest: Optional[str]
    source: str


def _resolve(path: Path) -> Path:
    return path.expanduser().resolve(strict=False)


def _stable_version(value: str) -> Optional[tuple[int, int, int]]:
    match = _VERSION_RE.fullmatch(value)
    return tuple(int(part) for part in match.groups()) if match else None


def _copy_identity(member: SkillCopy) -> tuple[str, str, Optional[tuple[int, int, int]]]:
    parts = member.path.parts
    if member.source == "omp-cache" and len(parts) >= 7 and parts[-7:-3] == (".omp", "plugins", "cache", "plugins") and parts[-2] == "skills":
        fields = parts[-3].split("___")
        if len(fields) == 3 and all(fields):
            return fields[0], fields[1], _stable_version(fields[2])
    return "", "", None


def _skill_name(directory: Path) -> str:
    """Use frontmatter name when available, otherwise the direct directory name."""
    manifest = directory / "SKILL.md"
    if manifest.is_symlink():
        return directory.name
    try:
        text = manifest.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return directory.name
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end >= 0:
            for line in text[4:end].splitlines():
                key, sep, value = line.partition(":")
                if sep and key.strip() == "name":
                    value = value.strip().strip("\"'")
                    if value:
                        return value
    return directory.name


def _directory_digest(directory: Path) -> Optional[str]:
    """Hash skill files without following symlinks; return None if any read fails."""
    digest = hashlib.sha256()
    entries: list[Path] = []
    stack = [directory]
    while stack:
        current = stack.pop()
        try:
            children = sorted(current.iterdir(), key=lambda p: p.name, reverse=True)
        except OSError:
            return None
        for entry in children:
            try:
                mode = entry.lstat().st_mode
            except OSError:
                return None
            entries.append(entry)
            if stat.S_ISDIR(mode) and not stat.S_ISLNK(mode):
                stack.append(entry)
    entries.sort(key=lambda p: p.relative_to(directory).as_posix())
    try:
        for entry in entries:
            relative = entry.relative_to(directory).as_posix()
            digest.update(relative.encode("utf-8", "surrogateescape"))
            digest.update(b"\0")
            mode = entry.lstat().st_mode
            if stat.S_ISLNK(mode):
                digest.update(b"L\0")
                digest.update(os.readlink(str(entry)).encode("utf-8", "surrogateescape"))
            elif stat.S_ISREG(mode):
                digest.update(b"F\0")
                with entry.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(65536), b""):
                        digest.update(chunk)
            elif stat.S_ISDIR(mode):
                digest.update(b"D\0")
    except OSError:
        return None
    return digest.hexdigest()


def _direct_skills(root: Path, source: str, issues: list[dict[str, str]]) -> list[SkillCopy]:
    found: list[SkillCopy] = []
    if root.is_symlink():
        if not root.exists():
            issues.append({"severity": "review", "code": "broken-symlink", "path": str(root), "message": "Skill root symlink target is missing."})
        return found
    if not root.exists():
        return found
    try:
        children = sorted(root.iterdir(), key=lambda p: p.name.casefold())
    except OSError as exc:
        issues.append({"severity": "review", "code": "directory-unreadable", "path": str(root), "message": str(exc)})
        return found
    for child in children:
        if child.is_symlink():
            if not child.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(child), "message": "Skill directory symlink target is missing."})
            continue
        if not child.is_dir():
            continue
        manifest = child / "SKILL.md"
        if manifest.is_symlink():
            if not manifest.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(manifest), "message": "Skill manifest symlink target is missing."})
            continue
        if not manifest.is_file():
            continue
        digest = _directory_digest(child)
        if digest is None:
            issues.append({"severity": "incomplete", "code": "skill-digest-failed", "path": str(child),
                           "message": "Could not read all skill content needed to compare copies."})
        found.append(SkillCopy(_skill_name(child), child, digest, source))
        stack = [child]
        while stack:
            current = stack.pop()
            try:
                entries = list(current.iterdir())
            except OSError:
                issues.append({"severity": "review", "code": "scan-error", "path": str(current), "message": "Could not inspect skill directory."})
                continue
            for entry in entries:
                if entry.is_symlink():
                    if not entry.exists():
                        issues.append({"severity": "review", "code": "broken-symlink", "path": str(entry), "message": "Skill content symlink target is missing."})
                elif entry.is_dir():
                    stack.append(entry)
    return found


def _inventory(project: Path, home: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    copies: list[SkillCopy] = []
    issues: list[dict[str, str]] = []
    seen_skill_roots: set[str] = set()
    for base_name, source in (
        (".agents/skills", "project:.agents/skills"),
        (".claude/skills", "project:.claude/skills"),
        (".omp/skills", "project:.omp/skills"),
        (".agents/skills", "user:.agents/skills"),
        (".claude/skills", "user:.claude/skills"),
        (".omp/skills", "user:.omp/skills"),
        (".omp/agent/skills", "user:.omp/agent/skills"),
        (".codex/skills", "user:.codex/skills"),
    ):
        owner = project if source.startswith("project:") else home
        root = owner / base_name
        if root.parent.is_symlink():
            if not root.parent.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(root.parent), "message": "Skill root parent symlink target is missing."})
            continue
        root_key = os.path.abspath(str(root))
        if root_key in seen_skill_roots:
            continue
        seen_skill_roots.add(root_key)
        copies.extend(_direct_skills(root, source, issues))
    aliases = home / ".omp/plugins/cache/plugins"
    if aliases.is_symlink():
        if not aliases.exists():
            issues.append({"severity": "review", "code": "broken-symlink", "path": str(aliases), "message": "Cached OMP plugin alias directory target is missing."})
    elif aliases.is_dir():
        try:
            for alias in sorted(aliases.iterdir(), key=lambda p: p.name.casefold()):
                if alias.is_symlink() and not alias.exists():
                    issues.append({"severity": "review", "code": "broken-symlink", "path": str(alias), "message": "Cached OMP plugin alias target is missing."})
        except OSError:
            issues.append({"severity": "review", "code": "scan-error", "path": str(aliases), "message": "Could not inspect cached OMP plugin aliases."})
    cache_roots = (home / ".cache/omp/plugins", home / ".omp/plugins", home / ".local/share/omp/plugins")
    seen_roots: set[str] = set()
    for cache in cache_roots:
        if cache.is_symlink():
            if not cache.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(cache), "message": "OMP cache directory symlink target is missing."})
            continue
        key = str(_resolve(cache))
        if key in seen_roots or not cache.is_dir():
            continue
        seen_roots.add(key)
        for root in _cache_skill_roots(cache, issues):
            copies.extend(_direct_skills(root, "omp-cache", issues))
    grouped: dict[str, list[SkillCopy]] = {}
    for copy in copies:
        grouped.setdefault(copy.name, []).append(copy)
    results: list[dict[str, Any]] = []
    for name in sorted(grouped, key=str.casefold):
        members = grouped[name]
        digest_incomplete = any(member.digest is None for member in members)
        variants: dict[str, list[SkillCopy]] = {}
        for member in members:
            if member.digest is not None:
                variants.setdefault(member.digest, []).append(member)
        classification = ("incomplete" if digest_incomplete else
                          "single" if len(members) == 1 else
                          "identical-mirror" if len(variants) == 1 else "content-conflict")
        identities = [_copy_identity(member) for member in members] if len(variants) > 1 else []
        if not digest_incomplete and len(variants) > 1 and all(identity[2] is not None for identity in identities):
            providers = {(identity[0], identity[1]) for identity in identities}
            versions = {identity[2] for identity in identities}
            if len(providers) == 1 and len(versions) == len(members):
                newest = max(identity[2] for identity in identities)
                classification = "older-cache-version"
        status = ("incomplete" if classification == "incomplete" else
                  "on-disk-conflict" if classification in ("content-conflict", "older-cache-version") else
                  "mirrored" if classification == "identical-mirror" else "single")
        newest_version = None
        if classification == "older-cache-version":
            newest_version = ".".join(str(part) for part in max(identity[2] for identity in identities))
        results.append({"name": name, "classification": classification, "newest_cache_version": newest_version, "status": status,
                        "scope": "on-disk inventory; this does not establish runtime visibility",
                        "copies": [{"source": member.source, "path": str(member.path), "sha256": member.digest} for member in members]})
        if classification == "identical-mirror":
            issues.append({"severity": "info", "code": "identical-skill-mirror", "path": name,
                           "message": "Identical on-disk copies were found; no content conflict is present."})
        if status == "on-disk-conflict":
            issues.append({"severity": "review", "code": "on-disk-skill-conflict", "path": name, "message": "On-disk copies with this skill name have different contents; runtime visibility is not inferred."})
    return results, issues


def _cache_skill_roots(cache: Path, issues: list[dict[str, str]]) -> list[Path]:
    """Return skill roots from one known plugin-cache layout, without recursion."""
    roots: list[Path] = []
    if cache.is_symlink() or not cache.is_dir():
        if cache.is_symlink() and not cache.exists():
            issues.append({"severity": "review", "code": "broken-symlink", "path": str(cache),
                           "message": "Plugin cache symlink target is missing."})
        return roots
    try:
        plugins = sorted(cache.iterdir(), key=lambda path: path.name.casefold())
    except OSError:
        issues.append({"severity": "review", "code": "scan-error", "path": str(cache),
                       "message": "Could not inspect plugin cache."})
        return roots
    for plugin in plugins:
        if plugin.is_symlink() or not plugin.is_dir():
            continue
        direct = plugin / "skills"
        if direct.is_symlink():
            if not direct.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(direct),
                               "message": "Cached plugin skills symlink target is missing."})
        elif direct.is_dir():
            roots.append(direct)
        try:
            children = sorted(plugin.iterdir(), key=lambda path: path.name.casefold())
        except OSError:
            continue
        for version in children:
            if version.is_symlink() or not version.is_dir():
                continue
            version_skills = version / "skills"
            if version_skills.is_symlink():
                if not version_skills.exists():
                    issues.append({"severity": "review", "code": "broken-symlink", "path": str(version_skills),
                                   "message": "Cached plugin skills symlink target is missing."})
            elif version_skills.is_dir():
                roots.append(version_skills)
            try:
                releases = sorted(version.iterdir(), key=lambda path: path.name.casefold())
            except OSError:
                continue
            for release in releases:
                if release.is_symlink() or not release.is_dir():
                    continue
                release_skills = release / "skills"
                if release_skills.is_symlink():
                    if not release_skills.exists():
                        issues.append({"severity": "review", "code": "broken-symlink", "path": str(release_skills),
                                       "message": "Cached plugin skills symlink target is missing."})
                elif release_skills.is_dir():
                    roots.append(release_skills)
        nested_plugins = plugin / "plugins"
        if nested_plugins.is_symlink() or not nested_plugins.is_dir():
            continue
        try:
            nested = sorted(nested_plugins.iterdir(), key=lambda path: path.name.casefold())
        except OSError:
            continue
        for nested_plugin in nested:
            if nested_plugin.is_symlink() or not nested_plugin.is_dir():
                continue
            nested_skills = nested_plugin / "skills"
            if nested_skills.is_symlink():
                if not nested_skills.exists():
                    issues.append({"severity": "review", "code": "broken-symlink", "path": str(nested_skills),
                                   "message": "Cached plugin skills symlink target is missing."})
            elif nested_skills.is_dir():
                roots.append(nested_skills)
    return list(dict.fromkeys(roots))


def _cache_identity(directory_name: str) -> tuple[str, str, Optional[tuple[int, int, int]]]:
    fields = directory_name.split("___")
    if len(fields) != 3 or not fields[0] or not fields[1]:
        return "", "", None
    return fields[0].casefold(), fields[1].casefold(), _stable_version(fields[2])


def _has_symlink_component(path: Path) -> bool:
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        try:
            if current.is_symlink():
                return True
        except OSError:
            return True
    return False


def _omp_cache_versions(home: Path) -> dict[tuple[str, str], tuple[int, int, int]]:
    result: dict[tuple[str, str], tuple[int, int, int]] = {}
    roots = (home / ".omp/plugins/cache/plugins", home / ".cache/omp/plugins",
             home / ".omp/plugins", home / ".local/share/omp/plugins")
    for root in roots:
        if _has_symlink_component(root) or not root.is_dir():
            continue
        try:
            candidates = sorted(root.iterdir(), key=lambda path: path.name.casefold())
        except OSError:
            continue
        for candidate in candidates:
            if candidate.is_symlink() or not candidate.is_dir():
                continue
            market, package, version = _cache_identity(candidate.name)
            if version is not None:
                key = (market, package)
                result[key] = max(result.get(key, version), version)
    return result


def _client_cache_versions(root: Path) -> dict[tuple[str, str], tuple[int, int, int]]:
    """Read only marketplace/package/version directory names from a bounded client cache."""
    result: dict[tuple[str, str], tuple[int, int, int]] = {}
    if _has_symlink_component(root) or not root.is_dir():
        return result
    try:
        marketplaces = sorted(root.iterdir(), key=lambda path: path.name.casefold())
    except OSError:
        return result
    for marketplace in marketplaces:
        if marketplace.is_symlink() or not marketplace.is_dir():
            continue
        fields = marketplace.name.split("___")
        if len(fields) == 2 and fields[0] and fields[1]:
            try:
                versions = sorted(marketplace.iterdir(), key=lambda path: path.name.casefold())
            except OSError:
                continue
            for version_dir in versions:
                if version_dir.is_symlink() or not version_dir.is_dir():
                    continue
                version = _stable_version(version_dir.name)
                if version is not None:
                    key = (fields[0].casefold(), fields[1].casefold())
                    result[key] = max(result.get(key, version), version)
            continue
        try:
            packages = sorted(marketplace.iterdir(), key=lambda path: path.name.casefold())
        except OSError:
            continue
        for package in packages:
            if package.is_symlink() or not package.is_dir():
                continue
            try:
                version_dirs = sorted(package.iterdir(), key=lambda path: path.name.casefold())
            except OSError:
                continue
            for version_dir in version_dirs:
                if version_dir.is_symlink() or not version_dir.is_dir():
                    continue
                version = _stable_version(version_dir.name)
                if version is not None:
                    key = (marketplace.name.casefold(), package.name.casefold())
                    result[key] = max(result.get(key, version), version)
    return result


def _cross_client_drift(home: Path, issues: list[dict[str, str]]) -> None:
    home = _resolve(home)
    omp = _omp_cache_versions(home)
    if not omp:
        return
    drifts: dict[tuple[str, str], set[str]] = {}
    for client, root in (("codex", home / ".codex/plugins/cache"), ("claude", home / ".claude/plugins/cache")):
        for identity, client_version in _client_cache_versions(root).items():
            omp_version = omp.get(identity)
            if omp_version is not None and omp_version != client_version:
                drifts.setdefault(identity, set()).add(client)
    for identity, clients in drifts.items():
        package = "%s/%s" % identity
        issues.append({"severity": "review", "code": "cross-client-version-drift", "path": package,
                       "message": "Highest stable package versions differ on disk between OMP and %s; no active-version claim is made." %
                                  ", ".join(sorted(clients))})


def _skill_attribution(manifest: Path) -> Optional[str]:
    if manifest.is_symlink():
        return None
    try:
        text = manifest.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    match = re.search(r"(?im)^\s*X-Screenpipe-Agent\s*:\s*(claude|codex)\s*$", text)
    return match.group(1).casefold() if match else None


def _has_symlink_below(base: Path, target: Path) -> bool:
    try:
        relative = target.relative_to(base)
    except ValueError:
        return True
    current = base
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def _safe_local_target(collection: Path, candidate: Path) -> Optional[bool]:
    """Return whether a normalized local target exists without traversing symlinks."""
    try:
        relative = candidate.relative_to(collection)
    except ValueError:
        return None
    if "\x00" in str(candidate):
        return None
    current = collection
    try:
        for part in relative.parts:
            current = current / part
            if current.is_symlink():
                return None
        return candidate.is_file() or candidate.is_dir()
    except (OSError, ValueError):
        return None


def _markdown_lines(path: Path) -> Iterable[tuple[int, str]]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    fence: Optional[tuple[str, int]] = None
    in_indented_code = False
    previous_blank = True
    for number, line in enumerate(text.splitlines(), 1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence is not None:
            if marker:
                char = marker.group(1)[0]
                size = len(marker.group(1))
                if char == fence[0] and size >= fence[1] and not marker.group(2).strip():
                    fence = None
            continue
        if not line.strip():
            previous_blank = True
            continue
        elif in_indented_code and (line.startswith("    ") or line.startswith("\t")):
            continue
        else:
            in_indented_code = False
        if marker:
            fence = (marker.group(1)[0], len(marker.group(1)))
            continue
        if previous_blank and (line.startswith("    ") or line.startswith("\t")):
            in_indented_code = True
            previous_blank = False
            continue
        previous_blank = False
        yield number, line


def _markdown_code_spans(line: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    position = 0
    while position < len(line):
        if line[position] != "`":
            position += 1
            continue
        end = position
        while end < len(line) and line[end] == "`":
            end += 1
        delimiter = line[position:end]
        close = line.find(delimiter, end)
        if close < 0:
            position = end
            continue
        spans.append((position, close + len(delimiter)))
        position = close + len(delimiter)
    return spans


def _markdown_link_targets(line: str) -> Iterable[str]:
    code_spans = _markdown_code_spans(line)
    opener = re.compile(r"\[[^\]]*\]\(")
    for match in opener.finditer(line):
        if any(start <= match.start() < end for start, end in code_spans):
            continue
        start = match.end()
        depth = 1
        escaped = False
        for index in range(start, len(line)):
            char = line[index]
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    yield line[start:index]
                    break


def _markdown_slug(value: str) -> str:
    value = re.sub(r"<[^>]*>", "", value).casefold().strip()
    value = re.sub(r"[^\w\-\s]", "", value, flags=re.UNICODE)
    return re.sub(r"\s", "-", value)


def _markdown_anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    previous_line: Optional[str] = None
    previous_number = 0
    for number, line in _markdown_lines(path):
        code_spans = _markdown_code_spans(line)
        for explicit in re.finditer(r"<[A-Za-z][^>]*?(?<![\w:-])id\s*=\s*[\"']([^\"']+)[\"']", line, re.I):
            if not any(start <= explicit.start() < end for start, end in code_spans):
                anchors.add(explicit.group(1))
        setext = re.match(r"^\s{0,3}(=+|-+)\s*$", line)
        if setext and previous_line is not None and number == previous_number + 1:
            explicit_heading = re.search(r"\s+\{#([^}]+)\}\s*$", previous_line)
            text = re.sub(r"\s+\{#[^}]+\}\s*$", "", previous_line)
            slug = _markdown_slug(text)
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            anchors.add(explicit_heading.group(1) if explicit_heading else slug + ("-%d" % count if count else ""))
        else:
            heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
            if heading:
                explicit_heading = re.search(r"\s+\{#([^}]+)\}\s*$", heading.group(1))
                text = re.sub(r"\s+\{#[^}]+\}\s*$", "", heading.group(1))
                slug = _markdown_slug(text)
                count = counts.get(slug, 0)
                counts[slug] = count + 1
                anchors.add(explicit_heading.group(1) if explicit_heading else slug + ("-%d" % count if count else ""))
        previous_line = line
        previous_number = number
    return anchors


def _local_markdown_candidates(collection: Path, base: Path, decoded: str) -> list[Path]:
    candidate = Path(os.path.abspath(os.path.normpath(str(base / decoded))))
    candidates = [candidate]
    if not candidate.suffix:
        candidates.extend((candidate.with_suffix(".md"), candidate / "README.md", candidate / "index.md"))
    return [path for path in candidates if _safe_local_target(collection, path) is True]


def _valid_fragment(target: Path, fragment: str, cache: dict[Path, set[str]]) -> bool:
    if not fragment:
        return True
    if target.is_dir():
        candidates = (target / "README.md", target / "index.md")
        target = next((path for path in candidates if _safe_local_target(target.parent, path) is True), target)
    if not target.is_file() or target.suffix.casefold() != ".md":
        return False
    if target not in cache:
        cache[target] = _markdown_anchors(target)
    return fragment in cache[target]


def _advisory_checks(project: Path, home: Path, inventory: list[dict[str, Any]], issues: list[dict[str, str]]) -> None:
    copies = [(item["name"], copy) for item in inventory for copy in item["copies"]]
    issue_groups: dict[tuple[Any, ...], dict[str, Any]] = {}

    def report(code: str, path: str, line: Optional[int], message: str, severity: str = "review",
               detail: Optional[str] = None, group_key: Optional[tuple[Any, ...]] = None) -> None:
        key = group_key if group_key is not None else ("path", code, path)
        existing = issue_groups.get(key)
        location = {"path": path, "severity": severity}
        if line is not None:
            location["line"] = str(line)
        if existing is not None:
            locations = existing.setdefault("locations", [])
            if location not in locations:
                locations.append(location)
            if severity == "review":
                existing["severity"] = "review"
            return
        issue = {"severity": severity, "code": code, "path": path, "message": message}
        if line is not None:
            issue["line"] = str(line)
        if detail is not None:
            issue["target"] = detail
        issue["locations"] = [location]
        issue_groups[key] = issue
        issues.append(issue)

    package_by_name: dict[str, set[tuple[str, str]]] = {}
    clients_by_name: dict[str, dict[str, set[str]]] = {}
    attribution_by_name: dict[str, set[Optional[str]]] = {}
    markers_by_name: dict[str, set[bool]] = {}
    for name, copy in copies:
        manifest = Path(copy["path"]) / "SKILL.md"
        if copy["source"] == "omp-cache":
            package_name = Path(copy["path"]).parent.parent.name
            market, package, version = _cache_identity(package_name)
            if market and package:
                package_by_name.setdefault(name, set()).add((market, package))
                if version is not None:
                    copy["cache_version"] = ".".join(str(part) for part in version)
                copy["package"] = "%s/%s" % (market, package)
        client = "codex" if copy["source"].endswith((".agents/skills", ".codex/skills")) else (
            "claude" if copy["source"].endswith(".claude/skills") else "omp" if "omp" in copy["source"] else "unknown")
        clients_by_name.setdefault(name, {}).setdefault(client, set()).add(copy["path"])
        attribution_by_name.setdefault(name, set()).add(_skill_attribution(manifest))
        try:
            text = manifest.read_text(encoding="utf-8", errors="replace") if not manifest.is_symlink() else ""
        except OSError:
            text = ""
        markers_by_name.setdefault(name, set()).add("<!-- zenflow-context-guard:begin -->" in text)

    for name, values in attribution_by_name.items():
        if len(values) > 1:
            report("client-specific-variant", name, None, "Same-named copies have differing X-Screenpipe-Agent client attribution.")
    for name, packages in package_by_name.items():
        if len(packages) > 1:
            report("name-collision", name, None, "The same skill name is present in different OMP plugin packages.")
    classifications = {item["name"]: item["classification"] for item in inventory}
    for name, clients in clients_by_name.items():
        if classifications.get(name) == "identical-mirror":
            continue
        for client, sources in clients.items():
            if len(sources) > 1:
                report("ambiguous-resolution", name, None, "Multiple on-disk skill sources may resolve for client %s." % client)
    for name, markers in markers_by_name.items():
        if len(markers) > 1:
            report("runtime-guard-drift", name, None, "Same-named SKILL.md copies differ in Zenflow context-guard marker presence.")

    _cross_client_drift(home, issues)
    available_names = {item["name"].casefold() for item in inventory}
    path_reference = re.compile(
        r"(?<![A-Za-z0-9_/.])(?P<root>\.(?:agents|claude|omp|codex)/skills)/"
        r"(?P<name>[A-Za-z0-9_.-]+)(?:/SKILL\.md)?(?=$|[\s`\"'<>),.;:])"
    )
    absolute_skill_reference = re.compile(
        r"(?<![A-Za-z0-9_])(?P<path>(?:~|/)[^\s`\"'<>),;]*?)"
        r"(?P<root>/\.(?:agents|claude|omp|codex)/skills)/"
        r"(?P<name>[A-Za-z0-9_.-]+)(?:/SKILL\.md)?(?=$|[\s`\"'<>),.;:])"
    )
    reference_patterns = (
        re.compile(r"(?<![A-Za-z0-9_])skill://([A-Za-z0-9_.-]*[A-Za-z0-9_-])(?=$|[/\s`\"'<>),;:.])"),
        re.compile(r"(?i)\bread\s+`([A-Za-z0-9_.-]+)`"),
        re.compile(r"(?i)`([A-Za-z0-9_.-]+)`\s+skill\b"),
    )
    supplied_homes = {str(home).rstrip(os.sep), str(_resolve(home)).rstrip(os.sep)}
    configured_skill_roots = (
        project / ".agents/skills", project / ".claude/skills", project / ".omp/skills",
        home / ".agents/skills", home / ".claude/skills", home / ".omp/skills",
        home / ".omp/agent/skills", home / ".codex/skills",
    )
    anchors_cache: dict[Path, set[str]] = {}
    def template_context(path: Path, line_number: int) -> bool:
        active_levels: list[int] = []
        for number, row in _markdown_lines(path):
            if number > line_number:
                break
            heading = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", row)
            if not heading:
                continue
            level = len(heading.group(1))
            active_levels = [active for active in active_levels if active < level]
            if re.search(r"\b(?:skill\s+)?templates?\b", heading.group(2), re.I):
                active_levels.append(level)
        return bool(active_levels)

    for skill_name, copy in copies:
        skill_root = Path(copy["path"])
        collection = skill_root.parent
        owner = project if copy["source"].startswith("project:") else home
        markdown_files: list[Path] = []
        stack = [skill_root]
        while stack:
            directory = stack.pop()
            try:
                children = sorted(directory.iterdir(), key=lambda path: path.name.casefold(), reverse=True)
            except OSError:
                continue
            for entry in children:
                if entry.is_symlink():
                    continue
                if entry.is_dir():
                    stack.append(entry)
                elif entry.is_file() and entry.suffix.casefold() == ".md":
                    markdown_files.append(entry)
        for markdown in markdown_files:
            relative_doc = markdown.relative_to(skill_root).as_posix()
            digest = copy["sha256"] or str(skill_root)
            for line_number, line in _markdown_lines(markdown):
                for target_text in _markdown_link_targets(line):
                    raw = target_text.strip()
                    if not raw or "\x00" in raw:
                        continue
                    if raw.startswith("<"):
                        close = raw.find(">")
                        if close < 0:
                            continue
                        target = raw[1:close].strip()
                    else:
                        target = raw.split(maxsplit=1)[0]
                    if not target or target.startswith(("/", "//")) or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target):
                        continue
                    try:
                        path_part, separator, fragment = target.partition("#")
                        path_part = path_part.split("?", 1)[0]
                        decoded = unquote(path_part)
                        fragment = unquote(fragment) if separator else ""
                        if "\x00" in decoded or "\x00" in fragment:
                            continue
                        if not decoded:
                            candidates = [markdown]
                        else:
                            candidates = _local_markdown_candidates(collection, markdown.parent, decoded)
                    except (OSError, ValueError):
                        continue
                    target_path = next((candidate for candidate in candidates
                                        if _valid_fragment(candidate, fragment, anchors_cache)), None)
                    if target.casefold() == "url" and target_path is None and template_context(markdown, line_number):
                        report("template-placeholder-link", str(markdown), line_number,
                               "Markdown template contains a placeholder URL, not a local link.",
                               severity="info", detail=target,
                               group_key=("template-placeholder-link", skill_name, digest, target, relative_doc))
                        continue
                    if candidates and target_path is None:
                        report("broken-markdown-link", str(markdown), line_number,
                               "Local Markdown link target or fragment is missing within this skills collection.",
                               detail=_safe_untruncated_text(target),
                               group_key=("broken-markdown-link", skill_name, digest, target, relative_doc))
                    elif not candidates and decoded:
                        probe = Path(os.path.abspath(os.path.normpath(str(markdown.parent / decoded))))
                        probes = [probe] if probe.suffix else [
                            probe, probe.with_suffix(".md"), probe / "README.md", probe / "index.md"
                        ]
                        if probes and all(_safe_local_target(collection, candidate) is False for candidate in probes):
                            report("broken-markdown-link", str(markdown), line_number,
                                   "Local Markdown link target or fragment is missing within this skills collection.",
                                   detail=_safe_untruncated_text(target),
                                   group_key=("broken-markdown-link", skill_name, digest, target, relative_doc))
                absolute_matches = list(absolute_skill_reference.finditer(line))
                absolute_spans = [match.span() for match in absolute_matches]
                for match in absolute_matches:
                    raw_path = match.group("path")
                    root_suffix = match.group("root")
                    if raw_path.startswith("~"):
                        target = home / raw_path[2:] / root_suffix.lstrip("/") / match.group("name") / "SKILL.md"
                    else:
                        target = Path(raw_path) / root_suffix.lstrip("/") / match.group("name") / "SKILL.md"
                    try:
                        target = Path(os.path.abspath(os.path.normpath(str(target))))
                    except (OSError, ValueError):
                        continue
                    authorized = next((root for root in configured_skill_roots
                                       if target == root or root in target.parents), None)
                    if (match.group("name").casefold() == "name" and
                            re.search(r"\btemplate\b", line, re.I)):
                        continue
                    if (authorized is not None and
                            not _has_symlink_below(project if authorized in configured_skill_roots[:3] else home, authorized) and
                            _safe_local_target(authorized, target) is False):
                        reference = match.group(0)
                        report("broken-skill-reference", str(markdown), line_number,
                               "Explicit local skill path is missing from its indicated root.",
                               detail=_safe_untruncated_text(reference),
                               group_key=("broken-skill-reference", skill_name, digest, reference, relative_doc))
                for match in path_reference.finditer(line):
                    if any(start <= match.start() < end for start, end in absolute_spans):
                        continue
                    target = owner / match.group("root") / match.group("name") / "SKILL.md"
                    try:
                        target = Path(os.path.abspath(os.path.normpath(str(target))))
                    except (OSError, ValueError):
                        continue
                    if (match.group("name").casefold() == "name" and
                            re.search(r"\btemplate\b", line, re.I)):
                        continue
                    if not _has_symlink_below(owner, owner / match.group("root")) and _safe_local_target(owner, target) is False:
                        reference = "%s/%s/SKILL.md" % (match.group("root"), match.group("name"))
                        report("broken-skill-reference", str(markdown), line_number,
                               "Explicit local skill path is missing from its indicated root.",
                               detail=reference,
                               group_key=("broken-skill-reference", skill_name, digest, reference, relative_doc))
                for pattern in reference_patterns:
                    for match in pattern.finditer(line):
                        name = match.group(1).casefold()
                        if pattern is reference_patterns[1] and (
                                "." in name or ("-" not in name and name not in available_names)):
                            continue
                        if pattern is reference_patterns[2] and re.match(
                                r"\s+packs?\b", line[match.end():], re.I):
                            continue
                        if name in available_names:
                            continue
                        report("broken-skill-reference", str(markdown), line_number,
                               "Explicit local skill reference does not match an inventoried skill.",
                               detail=name, group_key=("broken-skill-reference", skill_name, digest, name, relative_doc))
                personal_paths: list[tuple[int, int, str]] = []
                for match in re.finditer(r"(?:/Users|/home)/[^\s`\"'<>),;]+", line):
                    personal_paths.append((match.start(), match.end(), match.group(0).rstrip(".,:")))
                for supplied in supplied_homes:
                    if not supplied:
                        continue
                    for match in re.finditer(re.escape(supplied), line):
                        end = match.end()
                        if end < len(line) and line[end] not in "/ \t\r\n`\"'<>),.;:":
                            continue
                        while end < len(line) and line[end] not in " \t\r\n`\"'<>),;":
                            end += 1
                        detail = line[match.start():end].rstrip(".,:")
                        if not any(start == match.start() and value == detail
                                   for start, _, value in personal_paths):
                            personal_paths.append((match.start(), end, detail))
                for start, _, detail in sorted(personal_paths):
                    sentence_start = max(line.rfind(mark, 0, start) for mark in ".!?;")
                    context = line[sentence_start + 1:start]
                    historical_container = bool(re.fullmatch(
                        r"\s*(?:[-*+]\s+)?fixed\s+(?:the\s+)?docker\s+image(?:\s+[a-z0-9_-]+){0,6}\s+"
                        r"(?:for|to\s+chmod(?:\s+\d+)?)\s*`?\s*",
                        context, re.I
                    ))
                    historical_attribution = bool(re.fullmatch(
                        r"\s*(?:extracted|copied|adapted|derived)\s+[^;.!?]+?\s+from\s*`?", context, re.I
                    )) and detail.endswith(("/.claude/CLAUDE.md", "/AGENTS.md"))
                    historical = historical_container or historical_attribution
                    report("nonportable-path", str(markdown), line_number,
                           "Skill content contains an absolute personal home path, including the current home.",
                           severity="info" if historical else "review",
                           detail=_safe_untruncated_text(detail),
                           group_key=("nonportable-path", skill_name, digest, detail, relative_doc))


def _instruction_sizes(project: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    sizes: list[dict[str, Any]] = []
    issues: list[dict[str, str]] = []
    for filename in ("AGENTS.md", "CLAUDE.md"):
        path = project / filename
        if path.is_symlink():
            if not path.exists():
                issues.append({"severity": "review", "code": "broken-symlink", "path": str(path), "message": "Instruction file symlink target is missing."})
                continue
            try:
                path.resolve(strict=True).relative_to(project)
            except (OSError, ValueError):
                issues.append({"severity": "review", "code": "external-symlink", "path": str(path), "message": "Instruction file symlink points outside the project; target was not inspected."})
                continue
        if not path.exists():
            continue
        try:
            size = path.stat().st_size
        except OSError:
            issues.append({"severity": "review", "code": "file-unreadable", "path": str(path), "message": "Could not read instruction file size."})
            continue
        item: dict[str, Any] = {"path": str(path), "bytes": size}
        if filename == "AGENTS.md":
            item["codex_default_limit_bytes"] = CODEX_CONTEXT_LIMIT
            item["over_codex_default_limit"] = size > CODEX_CONTEXT_LIMIT
            if size > CODEX_CONTEXT_LIMIT:
                issues.append({"severity": "review", "code": "agents-md-size", "path": str(path), "message": "AGENTS.md exceeds Codex's default 32 KiB context-file limit; consider splitting or trimming it."})
        sizes.append(item)
    return sizes, issues


def _run(command: Sequence[str], timeout: int = COMMAND_TIMEOUT, cwd: Optional[Path] = None) -> tuple[int, str, str]:
    try:
        result = subprocess.run(command, cwd=str(cwd) if cwd else None, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return 124, "", "Command timed out."
    except OSError as exc:
        return 127, "", str(exc)


def _omp_diagnostics(omp: Path, project: Path, issues: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {"path": str(omp), "skill_list": None, "render_system": None}
    rc, out, err = _run([str(omp), "skill", "list", "--json"], cwd=project)
    if rc:
        issues.append({"severity": "incomplete", "code": "omp-skill-list-failed", "path": str(omp), "message": "OMP skill list failed (exit %d)." % rc})
    else:
        try:
            payload = json.loads(out)
            if not isinstance(payload, dict) or not isinstance(payload.get("skills"), list):
                raise ValueError("skill list JSON has no skills array")
            entries = payload["skills"]
            visible = hidden = 0
            descriptions = 0
            for entry in entries:
                if not isinstance(entry, dict):
                    raise ValueError("skill list contains an invalid entry")
                is_hidden = bool(entry.get("hide", False))
                hidden += int(is_hidden)
                visible += int(not is_hidden)
                descriptions += int(bool(str(entry.get("description", "")).strip()))
            warnings = payload.get("warnings", [])
            if not isinstance(warnings, list):
                raise ValueError("skill list warnings are not an array")
            result["skill_list"] = {"visible": visible, "hidden": hidden, "with_description": descriptions, "total": visible + hidden, "warnings": len(warnings)}
        except (ValueError, TypeError, json.JSONDecodeError):
            issues.append({"severity": "incomplete", "code": "omp-skill-list-invalid", "path": str(omp), "message": "OMP skill list returned unrecognized JSON; raw output was not retained."})

    counts: dict[str, Any] = {}
    for label, args in (("without_skills", ["--no-skills"]), ("with_skills", [])):
        try:
            with tempfile.TemporaryFile(mode="w+b") as output:
                proc = subprocess.run([str(omp), "render-system"] + args, cwd=str(project), stdin=subprocess.DEVNULL,
                                      stdout=output, stderr=subprocess.PIPE, timeout=COMMAND_TIMEOUT, check=False)
                output.seek(0, os.SEEK_END)
                byte_count = output.tell()
                if proc.returncode:
                    issues.append({"severity": "incomplete", "code": "omp-render-failed", "path": str(omp), "message": "OMP render-system %s failed (exit %d)." % (label, proc.returncode)})
                    counts[label] = {"status": "failed", "exit_code": proc.returncode}
                else:
                    counts[label] = {"status": "ok", "bytes": byte_count}
        except subprocess.TimeoutExpired:
            issues.append({"severity": "incomplete", "code": "omp-render-timeout", "path": str(omp), "message": "OMP render-system %s timed out." % label})
            counts[label] = {"status": "failed", "exit_code": 124}
        except OSError:
            issues.append({"severity": "incomplete", "code": "omp-render-failed", "path": str(omp), "message": "Could not run OMP render-system."})
            counts[label] = {"status": "failed", "exit_code": 127}
    result["render_system"] = counts
    return result


def _guard_summary(payload: Any) -> dict[str, int]:
    """Keep only aggregate counts from skill-guard's structured report."""
    if not isinstance(payload, dict):
        raise ValueError("skill-guard report is not an object")
    findings = payload.get("findings", [])
    warnings = payload.get("warnings", [])
    errors = payload.get("errors", [])
    if not all(isinstance(value, list) for value in (findings, warnings, errors)):
        raise ValueError("skill-guard report has invalid aggregate fields")
    return {"iocs": sum(1 for item in findings if isinstance(item, dict) and str(item.get("code", "")).startswith("ioc:")),
            "review": sum(1 for item in findings if isinstance(item, dict) and str(item.get("code", "")).startswith("review:")),
            "warnings": len(warnings), "errors": len(errors), "files": int(payload.get("files", 0)),
            "skills": int(payload.get("skills", 0))}


def _optional_lint(tool: Path, project: Path, issues: list[dict[str, str]]) -> dict[str, Any]:
    rc, out, _ = _run([str(tool), "--format", "json", str(project)], cwd=project)
    if rc not in (0, 1):
        issues.append({"severity": "incomplete", "code": "agnix-failed", "path": str(tool), "message": "agnix failed (exit %d)." % rc})
        return {"status": "failed", "exit_code": rc}
    try:
        payload = json.loads(out)
    except json.JSONDecodeError:
        issues.append({"severity": "incomplete", "code": "agnix-invalid", "path": str(tool), "message": "agnix returned invalid JSON; raw output was not retained."})
        return {"status": "failed", "exit_code": 1}
    summary = payload.get("summary") if isinstance(payload, dict) else None
    required_counts = ("errors", "warnings", "info")
    if not isinstance(summary, dict) or any(type(summary.get(key)) is not int or summary[key] < 0 for key in required_counts):
        issues.append({"severity": "incomplete", "code": "agnix-invalid", "path": str(tool), "message": "agnix JSON did not include valid errors, warnings, and info counts."})
        return {"status": "failed", "exit_code": 1}
    compact = {key: summary[key] for key in required_counts}
    status = "findings" if rc == 1 or any(compact[key] for key in ("errors", "warnings")) else "ok"
    if status == "findings":
        issues.append({"severity": "review", "code": "agnix-findings", "path": str(tool), "message": "agnix reported lint findings."})
    return {"status": status, "summary": compact}


def _examples(inventory: Iterable[dict[str, Any]], issues: list[dict[str, str]]) -> list[str]:
    examples: list[str] = []
    categories: set[str] = set()
    for item in inventory:
        if item["status"] == "on-disk-conflict" and "on-disk-skill-conflict" not in categories:
            categories.add("on-disk-skill-conflict")
            examples.append("Compare the listed on-disk copies of skill '%s' and choose an authoritative version." % item["name"])
    templates = {"broken-symlink": "Repair or remove the broken symlink at %s.",
                 "external-symlink": "Replace the external instruction-file symlink at %s with project-local content or an approved reference.",
                 "agents-md-size": "Review %s and move reusable detail into referenced files."}
    for issue in issues:
        if issue["severity"] != "review":
            continue
        template = templates.get(issue["code"])
        if template is not None and issue["code"] not in categories:
            categories.add(issue["code"])
            examples.append(template % issue["path"])
        if len(examples) >= 5:
            break
    return examples


def _safe_text(value: Any, limit: int = 240) -> str:
    text = str(value)
    escaped = "".join("\\x%02x" % ord(char) if ord(char) < 32 or ord(char) == 127 else char for char in text)
    return escaped if len(escaped) <= limit else escaped[:limit - 3] + "..."


def _issue_categories(issues: list[dict[str, Any]], limit: int = 5) -> list[tuple[str, list[dict[str, Any]]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for issue in issues:
        grouped.setdefault(issue["code"], []).append(issue)
    rank = {"incomplete": 0, "review": 1, "info": 2}
    ordered = sorted(
        grouped.items(),
        key=lambda item: (min(rank.get(issue["severity"], 3) for issue in item[1]), item[0]),
    )
    return ordered[:limit]


def _safe_untruncated_text(value: Any) -> str:
    text = str(value)
    return "".join("\\x%02x" % ord(char) if ord(char) < 32 or ord(char) == 127 else char for char in text)


def _optional_text(optional: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    omp = optional.get("omp")
    if isinstance(omp, dict):
        skill = omp.get("skill_list")
        if isinstance(skill, dict):
            lines.append("OMP skills: visible %(visible)d, hidden %(hidden)d, described %(with_description)d, warnings %(warnings)d" % skill)
        else:
            lines.append("OMP skills: unavailable")
        rendered = omp.get("render_system")
        if isinstance(rendered, dict):
            for label, title in (("without_skills", "without skills"), ("with_skills", "with skills")):
                item = rendered.get(label, {})
                if item.get("status") == "ok":
                    lines.append("OMP render %s: %d bytes" % (title, item.get("bytes", 0)))
                else:
                    lines.append("OMP render %s: %s" % (title, item.get("status", "unavailable")))
    agnix = optional.get("agnix")
    if isinstance(agnix, dict):
        summary = agnix.get("summary", {})
        lines.append("agnix: %s (errors %s, warnings %s, info %s)" % (agnix.get("status", "unknown"), summary.get("errors", "?"), summary.get("warnings", "?"), summary.get("info", "?")))
    guard = optional.get("guard")
    if isinstance(guard, dict):
        summary = guard.get("summary", {})
        lines.append("skill-guard: %s (IOC %s, review %s, warnings %s, errors %s; %s skills, %s files)" % (guard.get("status", "unknown"), summary.get("iocs", "?"), summary.get("review", "?"), summary.get("warnings", "?"), summary.get("errors", "?"), summary.get("skills", "?"), summary.get("files", "?")))
    return lines


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Project root to inspect (required).")
    parser.add_argument("--json", action="store_true", help="Emit compact JSON.")
    parser.add_argument("--omp", type=Path, help="Explicit trusted OMP executable; runs read-only diagnostics.")
    parser.add_argument("--agnix", type=Path, help="Explicit trusted agnix executable; runs project lint without fixes.")
    parser.add_argument("--guard", action="store_true", help="Run bundled sibling skill-guard on this project.")
    args = parser.parse_args(argv)
    for option in (args.omp, args.agnix):
        if option is not None and not option.is_absolute():
            parser.error("optional tool paths must be absolute")
    project = _resolve(args.project)
    if not project.is_dir():
        message = "Project path is not a directory: %s" % project
        if args.json:
            print(json.dumps({"status": "incomplete", "issues": [{"severity": "incomplete", "code": "project-not-directory", "path": str(project), "message": message}]}, separators=(",", ":")))
        else:
            print(_safe_text(message), file=sys.stderr)
        return 2
    home = _resolve(Path.home())
    inventory, issues = _inventory(project, home)
    _advisory_checks(project, home, inventory, issues)
    instruction_sizes, size_issues = _instruction_sizes(project)
    issues.extend(size_issues)
    optional: dict[str, Any] = {}
    if args.omp:
        optional["omp"] = _omp_diagnostics(_resolve(args.omp), project, issues)
    if args.agnix:
        optional["agnix"] = _optional_lint(_resolve(args.agnix), project, issues)
    if args.guard:
        guard = Path(__file__).resolve().parents[2] / "skill-guard" / "scripts" / "guard.py"
        if not guard.is_file():
            issues.append({"severity": "incomplete", "code": "guard-not-found", "path": str(guard), "message": "Bundled sibling skill-guard script was not found."})
            optional["guard"] = {"status": "unavailable"}
        else:
            rc, out, err = _run([sys.executable, "-I", "-S", "-B", str(guard), "--project", str(project), "--json"], timeout=180, cwd=project)
            if rc:
                if rc == 1:
                    try:
                        optional["guard"] = {"status": "findings", "summary": _guard_summary(json.loads(out))}
                        issues.append({"severity": "review", "code": "guard-findings", "path": str(guard), "message": "skill-guard reported findings."})
                    except json.JSONDecodeError:
                        issues.append({"severity": "incomplete", "code": "guard-invalid", "path": str(guard), "message": "skill-guard findings output was invalid or incomplete."})
                        optional["guard"] = {"status": "failed", "exit_code": rc}
                    except (ValueError, TypeError):
                        issues.append({"severity": "incomplete", "code": "guard-invalid", "path": str(guard), "message": "skill-guard findings output had invalid aggregate fields."})
                        optional["guard"] = {"status": "failed", "exit_code": rc}
                else:
                    issues.append({"severity": "incomplete", "code": "guard-failed", "path": str(guard), "message": "skill-guard failed or could not complete (exit %d)." % rc})
                    optional["guard"] = {"status": "incomplete" if rc == 2 else "failed", "exit_code": rc}
            else:
                try:
                    optional["guard"] = {"status": "ok", "summary": _guard_summary(json.loads(out))}
                except (json.JSONDecodeError, ValueError, TypeError):
                    issues.append({"severity": "incomplete", "code": "guard-invalid", "path": str(guard), "message": "skill-guard returned invalid or incomplete JSON; raw output was not retained."})
                    optional["guard"] = {"status": "failed", "exit_code": 1}
    incomplete = any(issue["severity"] == "incomplete" for issue in issues)
    review = any(issue["severity"] == "review" for issue in issues)
    status = "incomplete" if incomplete else "review" if review else "clean"
    report = {"status": status, "project": str(project), "skills": inventory, "instruction_files": instruction_sizes, "optional": optional, "issues": issues, "examples": _examples(inventory, issues)}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    else:
        print("Agent Doctor: %s" % status.upper())
        print("Project: %s" % _safe_text(project))
        print("Skills: %d" % len(inventory))
        counts = {classification: sum(1 for item in inventory if item["classification"] == classification) for classification in ("single", "identical-mirror", "older-cache-version", "content-conflict", "incomplete")}
        print("  Single: %d; identical mirrors: %d; older cache versions: %d; content conflicts: %d; incomplete: %d" % (counts["single"], counts["identical-mirror"], counts["older-cache-version"], counts["content-conflict"], counts["incomplete"]))

        print("Instruction files: %d" % len(instruction_sizes))
        for item in instruction_sizes:
            limit = " (over Codex 32 KiB default)" if item.get("over_codex_default_limit") else ""
            print("  %s: %d bytes%s" % (_safe_text(item["path"]), item["bytes"], limit))
        if optional:
            for line in _optional_text(optional):
                print("  " + _safe_text(line))
        if issues:
            counts = {severity: sum(1 for issue in issues if issue["severity"] == severity)
                      for severity in ("incomplete", "review", "info")}
            print("Issues: %d (incomplete: %d; review: %d; info: %d)" %
                  (len(issues), counts["incomplete"], counts["review"], counts["info"]))
            grouped = _issue_categories(issues)
            for code, members in grouped:
                example = next((issue for issue in members if issue["severity"] != "info"), members[0])
                print("  %-28s %4d  %s" % (code, len(members), _safe_text(example["message"])))
            total_categories = len({issue["code"] for issue in issues})
            if total_categories > len(grouped):
                print("  ... %d more categories; use --json for full inventory." % (total_categories - len(grouped)))
        for example in report["examples"]:
            print("  Action: " + _safe_text(example))
    return 2 if incomplete else 1 if review else 0


if __name__ == "__main__":
    raise SystemExit(main())
