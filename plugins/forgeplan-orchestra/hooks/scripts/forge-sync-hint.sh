#!/usr/bin/env bash
# Hint about /sync only after forgeplan activate or forgeplan new. Silent otherwise.

INPUT=$(cat)

if command -v jq &>/dev/null; then
  CMD=$(printf '%s' "$INPUT" | jq -ser '
    if length != 1 or (.[0] | type) != "object" then empty else .[0] end
    | if has("tool_input") and (.tool_input | type) == "object" and has("command") and (.tool_input | has("command")) and .command != .tool_input.command then empty else . end
    | if has("tool_input") then
        if (.tool_input | type) == "object" then .tool_input.command // empty else empty end
      else .command // empty end
    | select(type == "string")' 2>/dev/null || true)
elif command -v python3 &>/dev/null; then
  CMD=$(printf '%s' "$INPUT" | python3 -c '
import json, sys
p = json.load(sys.stdin)
if not isinstance(p, dict): sys.exit(0)
t = p.get("tool_input", p)
if not isinstance(t, dict): sys.exit(0)
if "tool_input" in p and "command" in p and "command" in t and p["command"] != t["command"]: sys.exit(0)
c = t.get("command", "")
if isinstance(c, str): print(c)
' 2>/dev/null || true)
else
  CMD=""
fi

[ -z "$CMD" ] && exit 0

case "$CMD" in
  *"forgeplan activate"*|*"forgeplan new"*)
    echo '{"message":"Consider /sync to keep Orchestra in sync."}'
    exit 0
    ;;
  *)
    exit 0
    ;;
esac
