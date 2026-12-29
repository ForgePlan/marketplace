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
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Optional, Sequence

CODEX_CONTEXT_LIMIT = 32 * 1024
COMMAND_TIMEOUT = 30
_VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\Z")


@dataclass(frozen=True)
class SkillCopy:
    name: str
    path: Path
    digest: str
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


def _directory_digest(directory: Path) -> str:
    """Hash skill file bytes without following symlinks."""
    digest = hashlib.sha256()
    entries: list[Path] = []
    stack = [directory]
    while stack:
        current = stack.pop()
        try:
            children = sorted(current.iterdir(), key=lambda p: p.name, reverse=True)
        except OSError:
            continue
        for entry in children:
            entries.append(entry)
            if entry.is_dir() and not entry.is_symlink():
                stack.append(entry)
    entries.sort(key=lambda p: p.relative_to(directory).as_posix())
    for entry in entries:
        relative = entry.relative_to(directory).as_posix()
        digest.update(relative.encode("utf-8", "surrogateescape"))
        digest.update(b"\0")
        try:
            if entry.is_symlink():
                digest.update(b"L\0")
                digest.update(os.readlink(str(entry)).encode("utf-8", "surrogateescape"))
            elif entry.is_file():
                digest.update(b"F\0")
                with entry.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(65536), b""):
                        digest.update(chunk)
            elif entry.is_dir():
                digest.update(b"D\0")
        except OSError:
            digest.update(b"ERROR\0")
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
        found.append(SkillCopy(_skill_name(child), child, _directory_digest(child), source))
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
        try:
            plugins = sorted(cache.iterdir(), key=lambda p: p.name.casefold())
        except OSError:
            issues.append({"severity": "review", "code": "scan-error", "path": str(cache), "message": "Could not inspect OMP plugin cache."})
            continue
        skill_roots: list[Path] = []
        for plugin in plugins:
            if plugin.is_symlink() or not plugin.is_dir():
                continue
            direct = plugin / "skills"
            if direct.is_symlink():
                if not direct.exists():
                    issues.append({"severity": "review", "code": "broken-symlink", "path": str(direct), "message": "Cached plugin skills symlink target is missing."})
            elif direct.is_dir():
                skill_roots.append(direct)
            nested_plugins = plugin / "plugins"
            if nested_plugins.is_symlink() or not nested_plugins.is_dir():
                continue
            try:
                nested = sorted(nested_plugins.iterdir(), key=lambda p: p.name.casefold())
            except OSError:
                continue
            for nested_plugin in nested:
                if nested_plugin.is_symlink() or not nested_plugin.is_dir():
                    continue
                nested_skills = nested_plugin / "skills"
                if nested_skills.is_symlink():
                    if not nested_skills.exists():
                        issues.append({"severity": "review", "code": "broken-symlink", "path": str(nested_skills), "message": "Cached plugin skills symlink target is missing."})
                elif nested_skills.is_dir():
                    skill_roots.append(nested_skills)
        for root in skill_roots:
            copies.extend(_direct_skills(root, "omp-cache", issues))

    grouped: dict[str, list[SkillCopy]] = {}
    for copy in copies:
        grouped.setdefault(copy.name, []).append(copy)
    results: list[dict[str, Any]] = []
    for name in sorted(grouped, key=str.casefold):
        members = grouped[name]
        variants: dict[str, list[SkillCopy]] = {}
        for member in members:
            variants.setdefault(member.digest, []).append(member)
        classification = "single" if len(members) == 1 else "identical-mirror" if len(variants) == 1 else "content-conflict"
        identities = [_copy_identity(member) for member in members] if len(variants) > 1 else []
        if len(variants) > 1 and all(identity[2] is not None for identity in identities):
            providers = {(identity[0], identity[1]) for identity in identities}
            versions = {identity[2] for identity in identities}
            if len(providers) == 1 and len(versions) == len(members):
                newest = max(identity[2] for identity in identities)
                classification = "older-cache-version"
        status = "on-disk-conflict" if classification in ("content-conflict", "older-cache-version") else ("mirrored" if classification == "identical-mirror" else "single")
        newest_version = None
        if classification == "older-cache-version":
            newest_version = ".".join(str(part) for part in max(identity[2] for identity in identities))
        results.append({"name": name, "classification": classification, "newest_cache_version": newest_version, "status": status,
                        "scope": "on-disk inventory; this does not establish runtime visibility",
                        "copies": [{"source": member.source, "path": str(member.path), "sha256": member.digest} for member in members]})
        if status == "on-disk-conflict":
            issues.append({"severity": "review", "code": "on-disk-skill-conflict", "path": name, "message": "On-disk copies with this skill name have different contents; runtime visibility is not inferred."})
    return results, issues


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
    status = "incomplete" if incomplete else "review" if issues else "clean"
    report = {"status": status, "project": str(project), "skills": inventory, "instruction_files": instruction_sizes, "optional": optional, "issues": issues, "examples": _examples(inventory, issues)}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    else:
        print("Agent Doctor: %s" % status.upper())
        print("Project: %s" % _safe_text(project))
        print("Skills: %d" % len(inventory))
        counts = {classification: sum(1 for item in inventory if item["classification"] == classification) for classification in ("single", "identical-mirror", "older-cache-version", "content-conflict")}
        print("  Single: %d; identical mirrors: %d; older cache versions: %d; content conflicts: %d" % (counts["single"], counts["identical-mirror"], counts["older-cache-version"], counts["content-conflict"]))

        print("Instruction files: %d" % len(instruction_sizes))
        for item in instruction_sizes:
            limit = " (over Codex 32 KiB default)" if item.get("over_codex_default_limit") else ""
            print("  %s: %d bytes%s" % (_safe_text(item["path"]), item["bytes"], limit))
        if optional:
            for line in _optional_text(optional):
                print("  " + _safe_text(line))
        if issues:
            counts = {severity: sum(1 for issue in issues if issue["severity"] == severity) for severity in ("incomplete", "review")}
            print("Issues: %d (incomplete: %d; review: %d)" % (len(issues), counts["incomplete"], counts["review"]))
            grouped: dict[str, list[dict[str, str]]] = {}
            for issue in issues:
                grouped.setdefault(issue["code"], []).append(issue)
            for code, members in list(grouped.items())[:5]:
                example = members[0]
                print("  %-28s %4d  %s" % (code, len(members), _safe_text(example["message"])))
            if len(grouped) > 5:
                print("  ... %d more categories; use --json for full inventory." % (len(grouped) - 5))
        for example in report["examples"]:
            print("  Action: " + _safe_text(example))
    return 2 if incomplete else 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
