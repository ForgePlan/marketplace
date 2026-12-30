#!/usr/bin/env python3
"""Check local AI-agent skills, their sources, and SHA-256 integrity."""

import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rules import CONTEXT_PRECEDENCE, Rules  # noqa: E402

BLOCK = 65536
OVERLAP = 4096
LOCK_LIMIT = 16 * 1024 * 1024
REFERENCE_FILES = {
    # Recognize only exact reference files from this package and prior releases.
    "test_rules.py": frozenset({
        "12a870c9c703e1d0a9dbe383169f4e3c222455fbaafbbccb3fea7405f95e7a8f",
        "b8dee52aa8a0d6691c02bbb6c7620e8e7bb7fccdd70365282bd89d8088e38398",
    }),
    "rules.py": frozenset({
        "cc57e107cdb42f28acea12f60571831e6a0f5969534fadc98b571184a02d8e5f",
        "5f3422e277687594540131ec14d403780af6ff5bf769690a54260eb9d6b7043a",
        "c888959b603635bd148e655f7d4b84ac0c7913789318d6e39d23cd5b5234ea4b",
    }),
    "ioc.json": frozenset({
        "c13678d3d6612462ba1d4087e41cdd4f7863865aed7ea8056f2c4638ad5b9080",
    }),
}


def is_reference_file(name, digest):
    return digest in REFERENCE_FILES.get(name, ())


AGENTS = "agents claude codex cursor hermes omp omp/agent pi/agent config/opencode opencode gemini gemini/config gemini/antigravity cline copilot config/agents codeium/windsurf roo trae kiro augment codebuddy commandcode continue crush factory goose junie kilocode kode mcpjam mux neovate openhands pochi qoder qwen zencoder config/goose config/crush windsurf openclaw/workspace".split()


def parser():
    p = argparse.ArgumentParser(description="Check local AI-agent skills, their sources, and SHA-256 integrity.")
    p.add_argument("--project", action="append", type=Path, default=[], metavar="PATH", help="use PATH as a project root instead of the current directory; repeatable")
    p.add_argument("--only", action="append", type=Path, default=[], metavar="PATH", help="scan only this file or directory; repeatable")
    p.add_argument("--external-root", action="append", type=Path, default=[], metavar="PATH", help="explicitly scan this real directory and descendants; repeatable")
    p.add_argument("--allow", type=Path, metavar="FILE", help="allowed sources, one per line")
    p.add_argument("--json", action="store_true", help="print JSON instead of a short report")
    p.add_argument("--snapshot", type=Path, metavar="NEW_FILE", help="create a new snapshot without overwriting an existing file")
    p.add_argument("--compare", type=Path, metavar="FILE", help="compare against a snapshot")
    return p


def canonical(path):
    return Path(path).resolve(strict=False)


def has_symlink_component(path):
    current = Path(path).absolute()
    for component in (current, *current.parents):
        try:
            if stat.S_ISLNK(component.lstat().st_mode):
                return True
        except OSError:
            return False
    return False


def reject_git_roots(roots, explicit_roots, result):
    """Reject explicit roots that are under a pruned .git directory."""
    explicit = {Path(os.path.abspath(os.fspath(root))) for root in explicit_roots}
    accepted = []
    for supplied in roots:
        root = Path(os.path.abspath(os.fspath(supplied)))
        if root in explicit and is_git_excluded(root):
            add_finding(result, "error:directory-skipped", root)
            result["errors"].append(f"{root}: explicit path is inside a skipped .git directory")
            continue
        accepted.append(root)
    return accepted


def is_git_excluded(path):
    if ".git" in path.parts:
        return True
    try:
        return ".git" in path.resolve(strict=True).parts
    except (OSError, RuntimeError):
        return False


def default_roots(projects):
    roots = []
    bases = [Path.home(), *(projects or [Path.cwd()])]
    for base in bases:
        base = canonical(base)
        for agent in AGENTS:
            prefix = base / ("." + agent)
            roots.extend((prefix / "skills", prefix / "plugins" / "cache", prefix / "plugins" / "marketplaces", prefix / "plugins" / "installed_plugins.json"))
        roots.extend((base / "skills-lock.json", base / ".agents" / "skills", base / ".agents" / ".skill-lock.json"))
    return roots



def add_finding(result, code, path, context=None):
    item = (code, str(path))
    if item not in result["_finding_keys"]:
        result["_finding_keys"].add(item)
        finding = {"code": code, "path": str(path)}
        if code == "review:direct-shell-download":
            finding["context"] = context or "unknown"
        result["findings"].append(finding)
        return
    if code == "review:direct-shell-download" and context:
        for finding in result["findings"]:
            if finding["code"] == code and finding["path"] == str(path):
                old = finding.get("context", "unknown")
                if CONTEXT_PRECEDENCE[context] > CONTEXT_PRECEDENCE[old]:
                    finding["context"] = context
                break


def load_database(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("version"), str) or not data["version"].strip():
        raise ValueError("missing version")
    for key in ("hosts", "repos", "sha256"):
        values = data.get(key)
        if not isinstance(values, list) or not values or any(not isinstance(value, str) or not value or value != value.lower() for value in values):
            raise ValueError(f"invalid {key}")
    return data


def load_allow(path, rules):
    if path is None:
        return None
    values = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        normalized, codes = rules.source(value)
        if normalized is None or codes:
            raise ValueError(f"invalid source in allow file: line {number}")
        values.add(normalized)
    return values


def is_within(path, roots):
    return path in roots or any(parent in roots for parent in path.parents)


def add_link(result, path, target, state):
    item = {"path": str(path), "target": str(target), "state": state}
    key = (item["path"], item["target"], item["state"])
    if key not in result["_link_keys"]:
        result["_link_keys"].add(key)
        result["links"].append(item)


def record_path_links(path, boundaries, result):
    path = Path(os.path.abspath(os.fspath(path)))
    for prefix in (path, *path.parents):
        if prefix == prefix.parent:
            continue
        try:
            if not stat.S_ISLNK(prefix.lstat().st_mode):
                continue
            raw_target = os.readlink(prefix)
        except OSError:
            continue
        try:
            target = prefix.resolve(strict=True)
            if is_git_excluded(target):
                state = "excluded"
            else:
                related = is_within(target, boundaries) or (prefix != path and any(target == root or target in root.parents for root in boundaries))
                state = "internal" if related else "external"
        except (OSError, RuntimeError):
            state = "broken"
        add_link(result, prefix, raw_target, state)


def walk(roots, explicit_roots, result, isolated_roots=(), visited_dirs=None):
    """Scan selected roots without allowing isolated roots to authorize each other."""
    if visited_dirs is None:
        visited_dirs = set()
    roots = [Path(os.path.abspath(os.fspath(root))) for root in roots]
    explicit = {Path(os.path.abspath(os.fspath(root))) for root in explicit_roots}
    roots = reject_git_roots(roots, explicit, result)
    explicit.intersection_update(roots)
    isolated = {Path(os.path.abspath(os.fspath(root))) for root in isolated_roots}
    if isolated:
        shared_roots = [root for root in roots if root not in isolated]
        shared_explicit = [root for root in explicit if root not in isolated]
        files = walk(shared_roots, shared_explicit, result, visited_dirs=visited_dirs) if shared_roots else []
        for root in roots:
            if root in isolated:
                files.extend(walk([root], [root], result, visited_dirs=visited_dirs))
        merged = {}
        for path, logical_paths in files:
            merged.setdefault(path, set()).update(logical_paths)
        return [(path, sorted(logical_paths)) for path, logical_paths in merged.items()]
    boundaries = []
    valid_explicit = set()
    for root in roots:
        try:
            root.lstat()
        except OSError:
            continue
        if root in explicit:
            try:
                boundaries.append(root.resolve(strict=True))
                valid_explicit.add(root)
            except (OSError, RuntimeError):
                continue
        elif not has_symlink_component(root):
            try:
                boundaries.append(root.resolve(strict=True))
            except (OSError, RuntimeError):
                continue
    boundaries = set(boundaries)
    queue = []
    for root in roots:
        record_path_links(root, boundaries, result)
        try:
            root.lstat()
        except FileNotFoundError:
            if root in explicit:
                result["errors"].append(f"{root}: explicit path missing")
                add_finding(result, "error:path-missing", root)
            continue
        except OSError as exc:
            result["errors"].append(f"{root}: {exc.__class__.__name__}")
            add_finding(result, "error:stat", root)
            continue
        if root in explicit:
            if root in valid_explicit:
                queue.append((root, root))
            else:
                add_finding(result, "error:path-unavailable", root)
                result["errors"].append(f"{root}: explicit path unavailable")
            continue
        if not has_symlink_component(root):
            queue.append((root, root))
            continue
        try:
            target = root.resolve(strict=True)
        except (OSError, RuntimeError):
            result["warnings"].append({"code": "link:broken", "path": str(root)})
            continue
        if is_within(target, boundaries):
            queue.append((root, root))
        else:
            result["warnings"].append({"code": "link:external", "path": str(root)})
            add_finding(result, "review:link-external", root)
    files = {}
    seen_dirs = set()
    while queue:
        logical, path = queue.pop()
        try:
            st = path.lstat()
        except OSError as exc:
            add_finding(result, "error:stat", logical)
            result["errors"].append(f"{logical}: {exc.__class__.__name__}")
            continue
        if stat.S_ISLNK(st.st_mode):
            try:
                target = path.resolve(strict=True)
            except (OSError, RuntimeError):
                result["warnings"].append({"code": "link:broken", "path": str(logical)})
                add_link(result, logical, os.readlink(path), "broken")
                continue
            target_text = os.readlink(path)
            if is_git_excluded(target):
                result["warnings"].append({"code": "link:excluded", "path": str(logical)})
                add_link(result, logical, target_text, "excluded")
                add_finding(result, "review:link-excluded", logical)
                continue
            if not is_within(target, boundaries):
                result["warnings"].append({"code": "link:external", "path": str(logical)})
                add_link(result, logical, target_text, "external")
                add_finding(result, "review:link-external", logical)
                continue
            add_link(result, logical, target_text, "internal")
            path = target
            try:
                st = path.stat()
            except OSError as exc:
                add_finding(result, "error:stat", logical)
                result["errors"].append(f"{logical}: {exc.__class__.__name__}")
                continue
        if stat.S_ISDIR(st.st_mode):
            try:
                physical_parent = path.resolve(strict=True)
            except (OSError, RuntimeError) as exc:
                add_finding(result, "error:directory", logical)
                result["errors"].append(f"{logical}: {exc.__class__.__name__}")
                continue
            if physical_parent.name == ".git":
                continue
            identity = (st.st_dev, st.st_ino)
            if identity in seen_dirs or physical_parent in visited_dirs:
                continue
            seen_dirs.add(identity)
            visited_dirs.add(physical_parent)
            try:
                with os.scandir(physical_parent) as entries:
                    queue.extend((physical_parent / entry.name, Path(entry.path)) for entry in entries)
            except OSError as exc:
                add_finding(result, "error:directory", logical)
                result["errors"].append(f"{logical}: {exc.__class__.__name__}")
        elif stat.S_ISREG(st.st_mode):
            actual = path.resolve(strict=True)
            files.setdefault(actual, set()).add(str(logical))
        else:
            add_finding(result, "error:special-file", logical)
            result["errors"].append(f"{logical}: special file")
    return [(path, sorted(logical_paths)) for path, logical_paths in files.items()]


def scan_file(path, logical_paths, rules, sha256_iocs, result, lock_bytes):
    digest = hashlib.sha256()
    tail = b""
    codes = {logical: set() for logical in logical_paths}
    contexts = {logical: None for logical in logical_paths}
    lock_paths = [logical for logical in logical_paths if Path(logical).name in ("skills-lock.json", ".skill-lock.json")]
    lock_data = bytearray() if lock_paths else None
    lock_too_large = False
    try:
        shell_script = None
        agent_instructions = {logical: None for logical in logical_paths}
        with path.open("rb") as stream:
            while True:
                block = stream.read(BLOCK)
                if not block:
                    break
                if shell_script is None:
                    shell_script = rules.is_shell_script(path, block[:256])
                    for logical in logical_paths:
                        agent_instructions[logical] = rules.is_agent_instruction(
                            Path(logical), block[:2048]
                        )
                digest.update(block)
                data = tail + block
                right_context = None
                lookahead_read = False
                for logical in logical_paths:
                    path_obj = Path(logical)
                    inspected = rules.inspect(path_obj, data)
                    codes[logical].update(inspected)
                    if "review:direct-shell-download" in inspected:
                        if not lookahead_read:
                            right_context = stream.peek(1024)[:1024]
                            lookahead_read = True
                        context = rules.direct_shell_context(
                            path_obj,
                            data,
                            shell_script=shell_script,
                            agent_instruction=agent_instructions[logical],
                            right_context=right_context or b"",
                            ignore_complete_before=len(tail),
                        )
                        if (
                            context
                            and (
                                contexts[logical] is None
                                or CONTEXT_PRECEDENCE[context]
                                > CONTEXT_PRECEDENCE[contexts[logical]]
                            )
                        ):
                            contexts[logical] = context
                tail = data[-OVERLAP:]
                if lock_data is not None and not lock_too_large:
                    if len(lock_data) + len(block) > LOCK_LIMIT:
                        lock_too_large = True
                        lock_data.clear()
                    else:
                        lock_data.extend(block)
    except (OSError, ValueError) as exc:
        for logical in logical_paths:
            add_finding(result, "error:read", logical)
            result["errors"].append(f"{logical}: {exc.__class__.__name__}")
        return
    result["files"] += 1
    hex_digest = digest.hexdigest()
    is_reference = is_reference_file(path.name, hex_digest)
    for logical in logical_paths:
        result["file_hashes"][logical] = hex_digest
        if is_reference:
            codes[logical].clear()
            result["reference_files"].append({"path": logical, "sha256": hex_digest})
        if hex_digest in sha256_iocs:
            codes[logical].add("ioc:sha256")
        for code in codes[logical]:
            context = None
            if code == "review:direct-shell-download":
                context = contexts[logical] or "unknown"
            add_finding(result, code, logical, context)
    if lock_paths:
        for logical in lock_paths:
            if lock_too_large:
                lock_bytes[logical] = None
                add_finding(result, "error:lock-too-large", logical)
                result["errors"].append(f"{logical}: lock exceeds {LOCK_LIMIT} bytes")
            else:
                lock_bytes[logical] = bytes(lock_data)


def inspect_locks(lock_bytes, rules, result):
    for path, raw in lock_bytes.items():
        if raw is None:
            continue
        try:
            doc = json.loads(raw)
            skills = doc.get("skills") if isinstance(doc, dict) else None
            if not isinstance(skills, dict):
                raise ValueError
            result["lock_entries"] += len(skills)
            for name, skill in skills.items():
                if not isinstance(name, str) or not isinstance(skill, dict) or not any(isinstance(skill.get(key), str) for key in ("source", "sourceUrl")):
                    raise ValueError
                for field in ("source", "sourceUrl"):
                    value = skill.get(field)
                    if value is None:
                        continue
                    if not isinstance(value, str):
                        raise ValueError
                    normalized, codes = rules.source(value)
                    result["sources"].update([normalized] if normalized else [])
                    for code in codes:
                        add_finding(result, code, f"{path}#skills[{name}].{field}")
        except (ValueError, TypeError, UnicodeError, json.JSONDecodeError, RecursionError):
            add_finding(result, "error:lock-structure", path)
            result["errors"].append(f"{path}: invalid lock structure")


def compare_snapshot(path, result):
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
        if (
            not isinstance(old, dict)
            or old.get("format") != 1
            or not isinstance(old.get("files"), dict)
            or any(not isinstance(key, str) or not isinstance(value, str) for key, value in old["files"].items())
            or not isinstance(old.get("links"), list)
            or any(not isinstance(item, dict) or not all(isinstance(item.get(key), str) for key in ("path", "target", "state")) for item in old["links"])
        ):
            raise ValueError
    except (OSError, ValueError, TypeError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        result["errors"].append(f"{path}: invalid snapshot ({exc.__class__.__name__})")
        add_finding(result, "error:snapshot", path)
        return
    before, after = old["files"], result["file_hashes"]
    old_links = {(item["path"], item["target"], item["state"]) for item in old["links"]}
    new_links = {(item["path"], item["target"], item["state"]) for item in result["links"]}
    links_added = [{"path": path, "target": target, "state": state} for path, target, state in sorted(new_links - old_links)]
    links_removed = [{"path": path, "target": target, "state": state} for path, target, state in sorted(old_links - new_links)]
    result["drift"] = {
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "changed": sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
        "links_added": links_added,
        "links_removed": links_removed,
        "links_changed": bool(links_added or links_removed),
    }
    if any((result["drift"]["added"], result["drift"]["removed"], result["drift"]["changed"])) or result["drift"]["links_changed"]:
        add_finding(result, "review:snapshot-drift", path)


def save_snapshot(path, result):
    if any(f["code"].startswith("ioc:") for f in result["findings"]) or result["errors"]:
        return False
    payload = {
        "format": 1,
        "files": result["file_hashes"],
        "links": sorted(result["links"], key=lambda item: (item["path"], item["target"], item["state"])),
        "warnings": sorted(result["warnings"], key=lambda item: (item["code"], item["path"])),
    }
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, indent=2, sort_keys=True)
            stream.write("\n")
    except BaseException:
        try:
            path.unlink()
        except OSError:
            pass
        raise
    return True


def safe_text(value):
    return "".join(f"\\x{ord(char):02x}" if ord(char) < 32 or ord(char) == 127 else char for char in str(value))


def main(argv=None):
    args = parser().parse_args(argv)
    result = {"areas": [], "skills": 0, "files": 0, "lock_entries": 0, "sources": set(), "findings": [], "warnings": [], "errors": [], "links": [], "file_hashes": {}, "reference_files": [], "drift": None, "snapshot": None, "_finding_keys": set(), "_link_keys": set()}
    program_dir = Path(__file__).resolve().parent
    try:
        data = load_database(program_dir.parent / "ioc.json")
        result["version"] = data["version"]
        sha256_iocs = set(data["sha256"])
        rules = Rules(data)
        allow = load_allow(args.allow, rules)
        rules = Rules(data, allow)
    except Exception as exc:
        print(f"skill-guard: could not load database/allow file ({exc.__class__.__name__})", file=sys.stderr)
        return 2
    if args.only:
        roots = [Path(os.path.abspath(os.fspath(path))) for path in args.only]
        explicit_roots = list(roots)
    else:
        roots = default_roots(args.project)
        explicit_roots = []
        if args.project:
            for project in args.project:
                project = canonical(project)
                if not project.is_dir():
                    add_finding(result, "error:project-unavailable", project)
                    result["errors"].append(f"{project}: project unavailable")
    # Explicit external roots are additive and never authorize links outside themselves.
    external_roots = []
    for supplied in args.external_root:
        raw = Path(supplied)
        if not raw.is_absolute():
            result["errors"].append(f"{raw}: external root must be absolute")
            add_finding(result, "error:external-root", raw)
            continue
        if ".." in raw.parts:
            result["errors"].append(f"{raw}: external root must not contain '..'")
            add_finding(result, "error:external-root", raw)
            continue
        root = Path(os.path.abspath(os.fspath(raw)))
        try:
            if (
                root == Path(root.anchor)
                or has_symlink_component(root)
                or not root.is_dir()
            ):
                raise ValueError
            physical_root = root.resolve(strict=True)
            if physical_root == Path(physical_root.anchor):
                raise ValueError
        except (OSError, RuntimeError, ValueError):
            result["errors"].append(f"{root}: external root must be a non-root real directory without symlink components")
            add_finding(result, "error:external-root", root)
            continue
        external_roots.append(physical_root)
    external_roots = reject_git_roots(external_roots, external_roots, result)
    original_roots = list(roots)
    original_explicit_roots = list(explicit_roots)
    all_roots = list(dict.fromkeys([*original_roots, *external_roots]))
    result["areas"] = [str(path) for path in all_roots if path.exists() or path.is_symlink()]
    lock_bytes = {}
    visited_dirs = set()
    files = walk(original_roots, original_explicit_roots, result, visited_dirs=visited_dirs)
    independent_roots = []
    selected_external = set()
    for external in sorted(set(external_roots), key=lambda path: (len(path.parts), str(path))):
        if is_within(external, selected_external):
            continue
        independent_roots.append(external)
        selected_external.add(external)
    if independent_roots:
        additional = walk(
            independent_roots, independent_roots, result, independent_roots, visited_dirs
        )
        merged = {}
        for path, logical_paths in (*files, *additional):
            merged.setdefault(path, set()).update(logical_paths)
        files = [(path, sorted(logical_paths)) for path, logical_paths in merged.items()]
    result["skills"] = sum(Path(logical).name.casefold() == "skill.md" for _, logical_paths in files for logical in logical_paths)
    for path, logical_paths in files:
        scan_file(path, logical_paths, rules, sha256_iocs, result, lock_bytes)
    inspect_locks(lock_bytes, rules, result)
    if args.compare:
        compare_snapshot(args.compare, result)
    if args.snapshot:
        try:
            created = save_snapshot(args.snapshot, result)
            result["snapshot"] = {"path": str(args.snapshot), "created": created}
        except OSError as exc:
            add_finding(result, "error:snapshot-write", args.snapshot)
            result["errors"].append(f"{args.snapshot}: {exc.__class__.__name__}")
            result["snapshot"] = {"path": str(args.snapshot), "created": False}
    result["sources"] = sorted(result["sources"])
    result["findings"].sort(key=lambda item: (item["path"], item["code"]))
    result["warnings"].sort(key=lambda item: (item["code"], item["path"]))
    if args.json:
        public = {key: value for key, value in result.items() if key not in ("file_hashes", "links", "_finding_keys", "_link_keys")}
        print(json.dumps(public, ensure_ascii=False, sort_keys=True))
    else:
        ioc_count = sum(item["code"].startswith("ioc:") for item in result["findings"])
        review_count = sum(item["code"].startswith("review:") for item in result["findings"])
        error_count = sum(item["code"].startswith("error:") for item in result["findings"])
        print(f"Database: {safe_text(data['version'])}")
        print(f"Areas: {len(result['areas'])}  Skills: {result['skills']}  Files: {result['files']}")
        print(f"Locks: {result['lock_entries']}  Sources: {len(result['sources'])}")
        print("Category     Count")
        print("-----------  -----")
        print(f"IOC matches  {ioc_count}")
        print(f"Review       {review_count}")
        print(f"Warnings     {len(result['warnings'])}")
        print(f"Errors       {error_count}")
        for source in result["sources"][:3]:
            print("SOURCE " + safe_text(source))
        if len(result["sources"]) > 3:
            print(f"... {len(result['sources']) - 3} more sources")
        shown_findings = {}
        for finding in result["findings"]:
            kind = finding["code"].split(":", 1)[0]
            if shown_findings.get(kind, 0) < 3:
                context = f"  context={safe_text(finding['context'])}" if "context" in finding else ""
                print(f"{safe_text(finding['code'])}  {safe_text(finding['path'])}{context}")
                shown_findings[kind] = shown_findings.get(kind, 0) + 1
        for kind in ("ioc", "review", "error"):
            total = sum(item["code"].startswith(kind + ":") for item in result["findings"])
            if total > shown_findings.get(kind, 0):
                print(f"... {total - shown_findings.get(kind, 0)} more {kind} findings; see --json")
        if result["reference_files"]:
            print(f"Bundled reference files: {len(result['reference_files'])}")
        for warning in result["warnings"][:3]:
            print(f"WARNING {safe_text(warning['code'])}  {safe_text(warning['path'])}")
        if len(result["warnings"]) > 3:
            print("... remaining warnings are available in --json")
        if result["drift"] is not None:
            print("Drift: " + json.dumps(result["drift"], ensure_ascii=False))
        if result["snapshot"] is not None:
            state = "created" if result["snapshot"]["created"] else "not created: IOC found or scan incomplete"
            print(f"Snapshot {state}: {safe_text(result['snapshot']['path'])}")
    return 2 if result["errors"] else 1 if result["findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
