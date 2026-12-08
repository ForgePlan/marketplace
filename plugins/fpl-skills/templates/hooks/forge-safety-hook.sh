#!/usr/bin/env bash
# forge-safety-hook.sh — Delegates to dev-toolkit safety hook + forgeplan fallback
# This avoids duplicating the safety logic maintained in dev-toolkit.
# Exit 0 = allow, Exit 2 = block (with JSON error message).

set -uo pipefail

# Delegate to the canonical safety hook.
# When both plugins are installed, dev-toolkit's hook runs first via its own hooks.json.
# This wrapper only runs its own checks if dev-toolkit is NOT installed.

DEVTOOLKIT_HOOK="${CLAUDE_PLUGIN_ROOT:-}/../../dev-toolkit/hooks/scripts/safety-hook.sh"
if [ -f "$DEVTOOLKIT_HOOK" ]; then
  # dev-toolkit is installed — its hook handles safety, we skip to avoid double-checking
  exit 0
fi

# --- Fallback: dev-toolkit not installed, run safety checks inline ---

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
      end' 2>/dev/null) || { echo '{"error":"Safety hook: invalid or ambiguous tool input."}'; exit 2; }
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
' 2>/dev/null) || { echo '{"error":"Safety hook: invalid or ambiguous tool input."}'; exit 2; }
else
  echo '{"error":"Safety hook: neither jq nor python3 available. Install jq."}'
  exit 2
fi
[ -z "$COMMAND" ] && exit 0

# --- Dangerous git operations ---
if echo "$COMMAND" | grep -qiE 'git\s+push\s+.*(-f|--force)\b'; then
  echo '{"error":"Blocked: git push --force can destroy remote history. Use --force-with-lease for a safer alternative."}'
  exit 2
fi

if echo "$COMMAND" | grep -qiE 'git\s+reset\s+--hard'; then
  echo '{"error":"Blocked: git reset --hard discards all uncommitted changes permanently. Stash your changes first or use git reset --soft."}'
  exit 2
fi

# git clean with force flag — but allow dry-run (-n)
if echo "$COMMAND" | grep -qiE 'git\s+clean\s+-[a-z]*f' && ! echo "$COMMAND" | grep -qiE 'git\s+clean\s+-[a-z]*n'; then
  echo '{"error":"Blocked: git clean -f permanently deletes untracked files. Use git clean -n (dry run) first to review what would be removed."}'
  exit 2
fi

# --- Destructive filesystem operations ---
if echo "$COMMAND" | grep -qiE '(sudo\s+)?rm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r|-r\s+-f|-f\s+-r)\s+(/(\s|$|\*)|~|\.\.|\$HOME|\*)'; then
  echo '{"error":"Blocked: rm -rf on root, home, parent directory, or wildcard is catastrophically destructive."}'
  exit 2
fi

# --- Destructive database operations (only when piped to SQL clients) ---
if echo "$COMMAND" | grep -qiE '(mysql|psql|sqlite3|sqlcmd)\s.*DROP\s+(TABLE|DATABASE)|DROP\s+(TABLE|DATABASE).*\|\s*(mysql|psql|sqlite3)'; then
  echo '{"error":"Blocked: DROP TABLE/DATABASE detected in SQL client context. Please confirm manually if this is intentional."}'
  exit 2
fi

# Command is safe — allow execution
exit 0
