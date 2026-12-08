#!/usr/bin/env bash
# Slop hint — only speaks for prose files, silent otherwise.
# Skips docs that are almost always intentional boilerplate (README, CHANGELOG, LICENSE).

INPUT=$(cat)

if command -v jq &>/dev/null; then
  FILE=$(printf '%s' "$INPUT" | jq -ser '
    if length != 1 or (.[0] | type) != "object" then empty else .[0] end
    | if has("tool_input") and (.tool_input | type) == "object" and has("file_path") and (.tool_input | has("file_path")) and .file_path != .tool_input.file_path then empty else . end
    | if has("tool_input") then
        if (.tool_input | type) == "object" then .tool_input.file_path // .tool_input.file // empty else empty end
      else .file_path // .file // empty end
    | select(type == "string")' 2>/dev/null || true)
elif command -v python3 &>/dev/null; then
  FILE=$(printf '%s' "$INPUT" | python3 -c '
import json, sys
p = json.load(sys.stdin)
if not isinstance(p, dict): sys.exit(0)
t = p.get("tool_input", p)
if not isinstance(t, dict): sys.exit(0)
if "tool_input" in p and "file_path" in p and "file_path" in t and p["file_path"] != t["file_path"]: sys.exit(0)
f = t.get("file_path", t.get("file", ""))
if isinstance(f, str): print(f)
' 2>/dev/null || true)
else
  FILE=""
fi

[ -z "$FILE" ] && exit 0

# Sanitize path — refuse anything with shell-unsafe characters.
[[ "$FILE" =~ ^[a-zA-Z0-9_./@:\ -]+$ ]] || exit 0

BASE=$(basename "$FILE")

# Skip conventional boilerplate docs — hinting on these is noise.
case "$BASE" in
  README*|CHANGELOG*|LICENSE*|CONTRIBUTING*|CODE_OF_CONDUCT*) exit 0 ;;
esac

case "$FILE" in
  *.md|*.mdx|*.markdown|*.txt|*.rst)
    echo '{"message":"slopocop: prose edited — run /slop-audit to check for AI tells, or /slop-humanize to rewrite."}'
    exit 0
    ;;
  *)
    exit 0
    ;;
esac
