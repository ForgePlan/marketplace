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
CONTEXT_PRECEDENCE = {
    "example-warning": 0,
    "historical": 1,
    "documentation": 2,
    "unknown": 3,
    "agent-instruction": 4,
    "executable": 5,
}
_DOWNLOAD_CONTEXT_COMMAND = re.compile(
    rb"\b(?:curl|wget|invoke-webrequest|irm)\b[^\r\n]{0,2048}?\|[ \t]*(?:sh|bash)\b"
)
_DOWNLOAD_CONTEXT_REMOVAL = re.compile(
    rb"\b(?:removed|removes|removal|deprecated|obsolete|previously|no longer)\b"
)
_DOWNLOAD_CONTEXT_PROCESS = re.compile(
    rb"\b(?:subprocess\.(?:run|popen|call|check_call|check_output)|os\.system|"
    rb"execsync|exec|system|popen|spawnsync|spawn)\s*\(",
    re.IGNORECASE,
)
_DOWNLOAD_CONTEXT_PRINT = re.compile(
    rb"\b(?:console\.(?:log|info|warn)|print|printf|write-output)\s*\(",
    re.IGNORECASE,
)
_DOWNLOAD_CONTEXT_CODE = re.compile(rb"</?code(?:\s[^>]*)?>", re.IGNORECASE)
_DOWNLOAD_CONTEXT_BOUNDARY = re.compile(rb"[.!?][ \t]+|\r?\n")
_DOWNLOAD_PLACEHOLDER = re.compile(
    rb"\b(?:curl|wget|invoke-webrequest|irm)\b(.*?)(?:\||$)", re.DOTALL
)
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

    @staticmethod
    def is_shell_script(path: Path, header: bytes) -> bool:
        """Identify shell source once, from its suffix or physical-file shebang."""
        if path.suffix.casefold() in {".sh", ".bash", ".zsh"}:
            return True
        return re.match(rb"#![^\r\n]*(?:/|\b)(?:ba|z|k)?sh\b", header[:256].lower()) is not None

    @staticmethod
    def is_agent_instruction(path: Path, header: bytes) -> bool:
        """Recognize conventional instruction names and generic agent frontmatter."""
        if path.name.casefold() in {"skill.md", "agents.md", "claude.md", "instructions.md"}:
            return True
        frontmatter = header[:2048]
        if not re.match(rb"---[ \t]*\r?\n", frontmatter):
            return False
        closing = re.search(rb"(?m)^---[ \t]*\r?$", frontmatter[4:])
        if closing is None:
            return False
        fields = frontmatter[4:4 + closing.start()]
        keys = {
            key.lower()
            for key in re.findall(rb"(?im)^[ \t]*(name|tools|model)[ \t]*:", fields)
        }
        return keys == {b"name", b"tools", b"model"}

    def direct_shell_context(
        self,
        path: Path,
        chunk: bytes,
        shell_script: bool | None = None,
        agent_instruction: bool | None = None,
        right_context: bytes = b"",
        ignore_complete_before: int = 0,
    ) -> str | None:
        """Classify direct-shell matches without ranking duplicates from overlap."""
        matches_by_pipeline = {}
        for kind, match in _direct_shell_match_groups(chunk.lower()):
            pipeline = _DOWNLOAD_CONTEXT_COMMAND.search(match.group(0).lower())
            if pipeline is None:
                continue
            pipeline_offset = match.start() + pipeline.start()
            previous = matches_by_pipeline.get(pipeline_offset)
            if previous is None or kind == "inline":
                matches_by_pipeline[pipeline_offset] = (kind, match)
        matches = [
            match
            for kind, match in matches_by_pipeline.values()
            if (
                match.end() if kind == "inline" else _matched_pipeline_end(match)
            ) > ignore_complete_before
        ]
        if not matches:
            return None
        if shell_script is None:
            shell_script = self.is_shell_script(path, chunk[:256])
        if agent_instruction is None:
            agent_instruction = self.is_agent_instruction(path, chunk[:2048])
        contexts = [
            _classify_download_context(
                path,
                chunk,
                match.start(),
                match.end(),
                shell_script,
                agent_instruction,
                right_context,
            )
            for match in matches
        ]
        return max(contexts, key=lambda value: CONTEXT_PRECEDENCE[value])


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


def _direct_shell_line_matches(folded: bytes):
    yield from re.finditer(
        rb"(?im)^[ \t]*(?:[`$>*+-][ \t]*)?(?:curl|wget|invoke-webrequest|irm)\b"
        rb"[^\r\n]{0,2048}?\|[ \t]*(?:sh|bash)(?:[ \t]|[`]|\r?$)[^\r\n]*\r?$",
        folded,
    )


def _direct_shell_inline_matches(folded: bytes):
    yield from re.finditer(
        rb"`(?:curl|wget|invoke-webrequest|irm)\b[^`\r\n]{0,2048}?"
        rb"\|[ \t]*(?:sh|bash)(?:[ \t][^`\r\n]*)?`",
        folded,
    )


def _direct_shell_match_groups(folded: bytes):
    if not any(
        token in folded
        for token in (b"curl ", b"curl\t", b"wget ", b"wget\t", b"irm ", b"invoke-webrequest")
    ):
        return
    if b"|" not in folded or not (b"sh" in folded or b"bash" in folded):
        return
    for match in _direct_shell_line_matches(folded):
        yield "line", match
    for match in _direct_shell_inline_matches(folded):
        yield "inline", match


def _direct_shell_matches(folded: bytes):
    seen = set()
    for _, match in _direct_shell_match_groups(folded):
        if match.span() not in seen:
            seen.add(match.span())
            yield match


def _has_direct_shell_download(folded: bytes) -> bool:
    return next(_direct_shell_matches(folded), None) is not None


def _matched_pipeline_end(match: re.Match[bytes]) -> int:
    pipeline = _DOWNLOAD_CONTEXT_COMMAND.search(match.group(0).lower())
    return match.start() + pipeline.end() if pipeline is not None else match.end()


def _is_placeholder_download(command: bytes) -> bool:
    match = _DOWNLOAD_PLACEHOLDER.search(command)
    if match is None:
        return False
    arguments = [
        item.strip(b'"').strip(b"'").strip(b"`").strip(b"()[]{};,")
        for item in match.group(1).split()
    ]
    arguments = [item for item in arguments if item and not item.startswith(b"-")]
    if not arguments:
        return True
    source = arguments[0].lower()
    return source in {
        b"...", b"\xe2\x80\xa6", b"url", b"<url>", b"your-url", b"<source>", b"source-url",
    }


def _call_is_open(before: bytes, match: re.Match[bytes]) -> bool:
    quote = 0
    escaped = False
    for value in before[:match.start()]:
        if quote:
            if escaped:
                escaped = False
            elif value == 92:
                escaped = True
            elif value == quote:
                quote = 0
        elif value in (34, 39, 96):
            quote = value
    if quote:
        return False

    depth = 0
    escaped = False
    for value in before[match.start():]:
        if quote:
            if escaped:
                escaped = False
            elif value == 92:
                escaped = True
            elif value == quote:
                quote = 0
            continue
        if value in (34, 39, 96):
            quote = value
        elif value == 40:
            depth += 1
        elif value == 41:
            depth -= 1
            if depth == 0:
                return False
    return depth > 0


def _classify_download_context(
    path: Path,
    chunk: bytes,
    start: int,
    end: int,
    shell_script: bool,
    agent_instruction: bool,
    right_context: bytes = b"",
) -> str:
    line_start = chunk.rfind(b"\n", 0, start) + 1
    line_prefix = chunk[max(line_start, start - 1024):start].lower()
    line_marker = chunk[line_start:min(start, line_start + 128)].lstrip().lower()
    right = chunk[end:min(len(chunk), end + 1024)].lower()
    if len(right) < 1024 and right_context:
        right += right_context[:1024 - len(right)].lower()
    name = path.name.casefold()
    suffix = path.suffix.casefold()
    markdown = suffix in {".md", ".mdx", ".rst", ".txt", ".adoc"}
    source = suffix in {".py", ".sh", ".bash", ".zsh", ".ps1", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl"}
    is_shell = shell_script or suffix in {".sh", ".bash", ".zsh"}

    preceding = None
    for candidate in _DOWNLOAD_CONTEXT_COMMAND.finditer(line_prefix):
        preceding = candidate
    left = line_prefix[preceding.end():] if preceding is not None else line_prefix
    clause_start = 0
    for boundary in _DOWNLOAD_CONTEXT_BOUNDARY.finditer(left):
        clause_start = boundary.end()
    left_clause = left[clause_start:]
    following = _DOWNLOAD_CONTEXT_COMMAND.search(right)
    if following is not None:
        right = right[:following.start()]
    boundary = _DOWNLOAD_CONTEXT_BOUNDARY.search(right)
    right_clause = right[:boundary.start()] if boundary is not None else right

    shell_comment = (
        (source or shell_script)
        and line_marker.startswith((b"#", b"//", b"/*"))
    )
    warning = any(token in left_clause for token in (
        b"example only", b"do not run", b"not executable", b"for illustration",
        b"do not execute", b"caution", b"placeholder",
    ))
    removal = _DOWNLOAD_CONTEXT_REMOVAL.search(
        left_clause + b" " + right_clause
    ) is not None
    command = chunk[start:min(end, start + 4096)].lower()
    before = chunk[max(0, start - 1024):start].lower()


    last_process = None
    for candidate in _DOWNLOAD_CONTEXT_PROCESS.finditer(before):
        if _call_is_open(before, candidate):
            last_process = candidate
    last_print = None
    for candidate in _DOWNLOAD_CONTEXT_PRINT.finditer(before):
        if _call_is_open(before, candidate):
            last_print = candidate
    active_call = max(
        (match for match in (last_process, last_print) if match is not None),
        key=lambda match: match.start(),
        default=None,
    )
    printed = (
        source
        and not is_shell
        and last_print is not None
        and active_call is last_print
    )
    source_executes = False
    if source and last_process is not None and active_call is last_process:
        call = last_process.group(0).lower()
        requires_shell = b"subprocess." in call or b"spawn" in call
        call_tail = right.split(b")", 1)[0]
        source_executes = not requires_shell or re.search(
            rb"\bshell\s*(?:=|:)\s*true\b", call_tail
        ) is not None

    last_code_open = -1
    last_code_close = -1
    if not is_shell:
        for tag in _DOWNLOAD_CONTEXT_CODE.finditer(before):
            if tag.group(0).startswith(b"</"):
                last_code_close = tag.start()
            else:
                last_code_open = tag.start()
    code_element = not is_shell and last_code_open > last_code_close

    if shell_comment:
        return "example-warning"
    if printed or code_element:
        return "documentation"
    if is_shell or source_executes:
        return "executable"
    historical_path = (
        name == "changelog.md"
        or name.startswith("old-")
        or any(part.casefold() in {"archive", "archives", "history", "historical", "deprecated", "changelog"} for part in path.parts)
    )
    if removal:
        return "historical"
    if warning:
        return "example-warning"
    if agent_instruction:
        return "agent-instruction"
    if historical_path:
        return "historical"
    if _is_placeholder_download(command):
        return "example-warning"
    if source:
        return "unknown"
    if markdown:
        return "documentation"
    if any(part.casefold() in {"docs", "documentation"} for part in path.parts):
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
