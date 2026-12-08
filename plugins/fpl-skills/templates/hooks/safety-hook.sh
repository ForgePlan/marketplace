#!/bin/bash
# PreToolUse:Bash safety hook — blocks dangerous commands before execution.
#
# Shipped as the canonical starter bundle for /smith-bootstrap Step 0d.
# To activate after copying to .claude/hooks/, add the following to .claude/settings.json:
#
#   {
#     "hooks": {
#       "PreToolUse": [
#         { "matcher": "Bash",
#           "hooks": [{ "type": "command", "command": ".claude/hooks/safety-hook.sh" }] }
#       ]
#     }
#   }
#
# Exit 0 = allow, Exit 2 = block with message to stderr.

# Claude sends tool_input.command; accept the legacy flat form only if consistent.
INPUT=$(cat)
if command -v jq &>/dev/null; then
  COMMAND=$(printf '%s' "$INPUT" | jq -ser '
    if length != 1 or (.[0] | type) != "object" then error("invalid payload") else .[0] end
    | if has("tool_name") and (.tool_name | type) != "string" then error("invalid tool_name")
      elif has("tool_name") and .tool_name != "Bash" then ""
      else
        if has("tool_input") and (.tool_input | type) != "object" then error("invalid tool_input") else . end
        | if has("tool_input") and (.tool_input | has("command")) then
            .tool_input.command as $c
            | if has("command") and .command != $c then error("conflicting commands") else $c end
          else .command end
        | if type == "string" and length > 0 then . else error("invalid command") end
      end' 2>/dev/null) || { echo 'Safety hook: invalid or ambiguous tool input.' >&2; exit 2; }
elif command -v python3 &>/dev/null; then
  COMMAND=$(printf '%s' "$INPUT" | python3 -c '
import json, sys
def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result
p = json.load(sys.stdin, object_pairs_hook=unique)
if not isinstance(p, dict): raise ValueError("invalid payload")
if "tool_name" in p and not isinstance(p["tool_name"], str): raise ValueError("invalid tool_name")
if "tool_name" in p and p["tool_name"] != "Bash": sys.exit(0)
t = p.get("tool_input", {})
if not isinstance(t, dict): raise ValueError("invalid tool_input")
c = t.get("command", p.get("command"))
if "command" in t and "command" in p and t["command"] != p["command"]: raise ValueError("conflicting commands")
if not isinstance(c, str) or not c: raise ValueError("invalid command")
print(c)
' 2>/dev/null) || { echo 'Safety hook: invalid or ambiguous tool input.' >&2; exit 2; }
else
  echo 'Safety hook: neither jq nor python3 available. Install jq.' >&2
  exit 2
fi
[ -z "$COMMAND" ] && exit 0

BLOCKED_PATTERNS=(
  "git push --force"
  "git push -f "
  "git push origin main"
  "git push origin dev"
  "git reset --hard"
  "git clean -fd"
  "rm -rf /"
  "rm -rf ~"
  "rm -rf ."
  "DROP TABLE"
  "DROP DATABASE"
  "git branch -D main"
  "git branch -D dev"
)

for pattern in "${BLOCKED_PATTERNS[@]}"; do
  if echo "$COMMAND" | grep -qi "$pattern"; then
    echo "BLOCKED: '$pattern' is not allowed. Use feature branch + PR workflow instead." >&2
    exit 2
  fi
done

exit 0
