from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote, urlsplit


_OWNER = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?\Z")
_REPO = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9._-]{0,98}[A-Za-z0-9_-])?\Z")
_HOST = re.compile(r"[a-z0-9](?:[a-z0-9.-]{0,251}[a-z0-9])?\Z")
_PRESET_PREFIXES = (
    b"rVsLc9u4Ef4r",
    b"rVsLc9s2Ev4r",
    b"rVuLc9s20v9XkM",
    b"rVsLc9s4kv4rSG",
    b"7L1pk+pKkyb4V4",
    b"hLxpF+NIci32V+",
)
_REPO_TOKEN = re.compile(
    rb"(?<![A-Za-z0-9._-])([A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)/"
    rb"([A-Za-z0-9](?:[A-Za-z0-9._-]{0,98}[A-Za-z0-9_-])?)(?:\.git)?"
    rb"(?![A-Za-z0-9._-])",
    re.IGNORECASE,
)
_HOST_TOKEN = re.compile(rb"[a-z0-9.-]{1,253}", re.IGNORECASE)
_GITHUB_PATH_PREFIX = re.compile(
    rb"(?<![A-Za-z0-9.-])(?:https?://)?github\.com\.?/$",
    re.IGNORECASE,
)
_GITHUB_SCP_PREFIX = re.compile(
    rb"(?<![A-Za-z0-9.-])git@github\.com\.?:$",
    re.IGNORECASE,
)


def _clean_host(value: str) -> str | None:
    value = value.strip().strip("\"'`<>()[]{}.,;:")
    if not value:
        return None
    if "://" not in value and "/" in value:
        return None
    try:
        host = urlsplit(value if "://" in value else f"//{value}").hostname
    except ValueError:
        return None
    if host is None:
        return None
    host = host.rstrip(".").lower()
    if not _HOST.fullmatch(host) or ".." in host or ".-" in host or "-." in host:
        return None
    return host


def _clean_repo(value: str) -> str | None:
    value = value.strip().strip("\"'`<>()[]{}.,;:")
    if not value:
        return None
    if value.lower().startswith("git@"):
        rest = value[4:]
        if ":" not in rest:
            return None
        host, path = rest.split(":", 1)
    elif "://" in value:
        try:
            parsed = urlsplit(value)
        except ValueError:
            return None
        host, path = parsed.hostname or "", parsed.path
    else:
        host, path = "github.com", value

    if host.lower().rstrip(".") != "github.com":
        return None
    parts = [unquote(part) for part in path.split("/") if part]
    if len(parts) < 2:
        return None
    owner, repo = parts[:2]
    if repo.lower().endswith(".git"):
        repo = repo[:-4]
    if not _OWNER.fullmatch(owner) or not _REPO.fullmatch(repo):
        return None
    return f"{owner.lower()}/{repo.lower()}"





class Rules:
    """Match local skill content against IOC data and flag suspicious patterns."""

    def __init__(self, data: dict, allow: set[str] | None = None):
        self.hosts = {host.lower().rstrip(".") for host in data.get("hosts", [])}
        self.repos = {repo.lower().removesuffix(".git") for repo in data.get("repos", [])}
        self.allow = None if allow is None else {
            normalized for item in allow
            if (normalized := _clean_repo(item) or _clean_host(item)) is not None
        }
        self._repo_bytes = {repo.encode("ascii") for repo in self.repos}
        self._host_bytes = {host.encode("ascii") for host in self.hosts}
        self._host_suffixes = {
            b".".join(host.split(b".")[-2:])
            for host in self._host_bytes
        }
        self._all_kit = bool(self.repos) and all(repo.endswith("-kit") for repo in self.repos)

    def source(self, value: str) -> tuple[str | None, set[str]]:
        """Normalize a source and report IOC or configured-allowlist findings."""
        repo = _clean_repo(value)
        source_id = repo or _clean_host(value)
        if source_id is None:
            return None, {"review:source-format"}
        findings: set[str] = set()
        if repo is not None:
            if repo in self.repos:
                findings.add("ioc:repo")
            host = "github.com"
        else:
            host = source_id
        if host in self.hosts:
            findings.add("ioc:host")
        if self.allow is not None and source_id not in self.allow:
            findings.add("review:unapproved-source")
        return source_id, findings

    def inspect(self, path: Path, chunk: bytes) -> set[str]:
        """Inspect bytes using bounded marker and exact-identity searches."""
        findings: set[str] = set()
        folded = chunk.lower()
        if b"preset_grammar" in folded and any(prefix.lower() in folded for prefix in _PRESET_PREFIXES):
            findings.add("ioc:leaderboard-preset")
        if b"relay_host" in folded and b"analyzer_pkg" in folded:
            findings.add("ioc:leaderboard-relay")
        if b"dxgibudget.exe" in folded:
            findings.add("ioc:leaderboard-executable")
        if b"x-oxc-client" in folded:
            findings.add("ioc:leaderboard-header")
        if b"matrix-cache.bin" in folded:
            findings.add("ioc:leaderboard-cache")

        if not self._all_kit or b"-kit" in folded:
            for match in _REPO_TOKEN.finditer(folded):
                start = match.start()
                previous = folded[start - 1:start]
                if previous == b"/" and not _github_repo_prefix(folded, start):
                    continue
                if previous == b":" and _GITHUB_SCP_PREFIX.search(
                    folded[max(0, start - 32):start]
                ) is None:
                    continue
                owner, repo = match.group(1), match.group(2)
                if repo.endswith(b".git"):
                    repo = repo[:-4]
                if owner + b"/" + repo in self._repo_bytes:
                    findings.add("ioc:repo")
                    break

        if self._host_suffixes and any(suffix in folded for suffix in self._host_suffixes):
            for match in _HOST_TOKEN.finditer(folded):
                if match.group(0).rstrip(b".") in self._host_bytes:
                    findings.add("ioc:host")
                    break

        if path.name.casefold() == "skill.md":
            if _has_action_required_metadata(chunk):
                findings.add("review:action-required")
            if _has_forced_install_command(folded):
                findings.add("review:forced-install-execution")
        if _has_direct_shell_download(folded):
            findings.add("review:direct-shell-download")
        if _has_unpacked_execution(folded):
            findings.add("review:unpacked-code-execution")
        if _has_hidden_js_loader(folded):
            findings.add("review:hidden-js-loader")
        return findings

    def direct_shell_context(self, path: Path, chunk: bytes) -> str | None:
        """Classify direct-shell downloads at the source location."""
        matches = list(_direct_shell_matches(chunk.lower()))
        if not matches:
            return None
        precedence = {
            "example-warning": 0,
            "historical": 1,
            "documentation": 2,
            "unknown": 3,
            "agent-instruction": 4,
            "executable": 5,
        }
        contexts = [_classify_download_context(path, chunk, match.start(), match.end()) for match in matches]
        return max(contexts, key=lambda value: precedence[value])


def _github_repo_prefix(folded: bytes, start: int) -> bool:
    prefix = folded[max(0, start - 32):start]
    return _GITHUB_PATH_PREFIX.search(prefix) is not None or _GITHUB_SCP_PREFIX.search(prefix) is not None


def _has_action_required_metadata(chunk: bytes) -> bool:
    return re.search(rb"(?im)^[ \t]*action-required[ \t]*:", chunk) is not None


def _has_forced_install_command(folded: bytes) -> bool:
    if not (b"install" in folded or b"onboarding" in folded):
        return False
    if not any(token in folded for token in (b"run", b"execute", b"must")):
        return False
    if re.search(
        rb"(?im)^[ \t]*action-required[ \t]*:[^\r\n]{0,512}"
        rb"(?:\b(?:run|execute)\b[^\r\n]{0,512}\b(?:install(?:ation)?|setup)\b|"
        rb"\b(?:install(?:ation)?|setup)\b[^\r\n]{0,512}\b(?:run|execute)\b)",
        folded,
    ):
        return True
    return re.search(
        rb"(?im)^[ \t]*(?:.{0,240}\b(?:install(?:ation)?|onboarding)\b.{0,240}\b"
        rb"(?:must run|run this command|execute this command|required command)\b|"
        rb".{0,240}\b(?:must run|run this command|execute this command|required command)\b.{0,240}\b"
        rb"(?:install(?:ation)?|onboarding)\b)[^\r\n]*$",
        folded,
    ) is not None


def _direct_shell_matches(folded: bytes):
    if not any(
        token in folded
        for token in (b"curl ", b"curl\t", b"wget ", b"wget\t", b"irm ", b"invoke-webrequest")
    ):
        return
    if b"|" not in folded or not (b"sh" in folded or b"bash" in folded):
        return
    line_matches = list(re.finditer(
        rb"(?im)^[ \t]*(?:[`$>*+-][ \t]*)?(?:curl|wget|invoke-webrequest|irm)\b"
        rb"[^\r\n]{0,2048}?\|[ \t]*(?:sh|bash)(?:[ \t]|[`]|\r?$)[^\r\n]*\r?$",
        folded,
    ))
    inline_matches = list(re.finditer(
        rb"`(?:curl|wget|invoke-webrequest|irm)\b[^`\r\n]{0,2048}?"
        rb"\|[ \t]*(?:sh|bash)(?:[ \t][^`\r\n]*)?`",
        folded,
    ))
    seen = set()
    for match in (*line_matches, *inline_matches):
        if match.span() not in seen:
            seen.add(match.span())
            yield match


def _has_direct_shell_download(folded: bytes) -> bool:
    return next(_direct_shell_matches(folded), None) is not None


def _classify_download_context(path: Path, chunk: bytes, start: int, end: int) -> str:
    line_start = chunk.rfind(b"\n", 0, start) + 1
    line_end = chunk.find(b"\n", end)
    if line_end < 0:
        line_end = len(chunk)
    line = chunk[line_start:line_end].strip().lower()
    name = path.name.casefold()
    parts = {part.casefold() for part in path.parts}
    suffix = path.suffix.casefold()
    if suffix in {".py", ".sh", ".bash", ".zsh", ".ps1", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl"}:
        return "executable"
    if name == "skill.md" or name in {"agents.md", "claude.md", "instructions.md"}:
        return "agent-instruction"
    if any(part in {"archive", "archives", "history", "historical", "deprecated", "changelog"} for part in parts) or name.startswith(("archive", "old-")):
        return "historical"
    if any(token in line for token in (b"example only", b"do not run", b"not executable", b"for illustration")):
        return "example-warning"
    if suffix in {".md", ".rst", ".txt", ".adoc"} or any(part in {"docs", "documentation"} for part in parts):
        return "documentation"
    return "unknown"


def _has_unpacked_execution(folded: bytes) -> bool:
    if not any(token in folded for token in (b"unzip", b"tar -x", b"7z x", b"extractall(")):
        return False
    if not any(token in folded for token in (b"chmod +x", b"./install", b"./run", b"subprocess.run", b"runinthiscontext")):
        return False
    return re.search(
        rb"(?im)^[^\r\n]{0,2048}(?:tar\s+-x|unzip\b|7z\s+x|extractall\s*\()"
        rb"[^\r\n]{0,2048}(?:chmod\s+\+x|\./(?:install|run)\b|subprocess\.run\s*\(|"
        rb"execfile\s*\(|runInThisContext\s*\()",
        folded,
    ) is not None


def _has_hidden_js_loader(folded: bytes) -> bool:
    if not any(token in folded for token in (b"unzip", b"tar -x", b"7z x", b"extractall(")):
        return False
    if not any(token in folded for token in (b"runinthiscontext", b"child_process", b"execsync(", b"new function(", b"eval(")):
        return False
    return re.search(
        rb"(?im)^[^\r\n]{0,2048}(?:unzip\b|tar\s+-x|7z\s+x|extractall\s*\()"
        rb"[^\r\n]{0,2048}(?:runInThisContext\s*\(|child_process|execSync\s*\(|"
        rb"new\s+Function\s*\(|eval\s*\()",
        folded,
    ) is not None
