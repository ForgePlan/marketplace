#!/usr/bin/env bash
# Hint about tests only when a new public function is added. Silent otherwise.
INPUT=$(cat)

if command -v jq &>/dev/null; then
  EVENT=$(printf '%s' "$INPUT" | jq -ser '
    if length != 1 or (.[0] | type) != "object" then empty
    elif (.[0] | has("tool_input")) and (.[0].tool_input | type) != "object" then empty
    elif (.[0] | has("tool_input")) and (.[0] | has("file_path")) and (.[0].tool_input | has("file_path")) and (.[0].file_path != .[0].tool_input.file_path) then empty
    else .[0] end
    | . as $p | (if (.tool_input | type) == "object" then .tool_input else . end) as $t
    | ($t.file_path // $t.file // "") as $f
    | if ($f | type) != "string" then empty
      else
        (if $p.tool_name == "Write" and ($p.tool_response.originalFile | type) == "string" and ($t.content | type) == "string" then [$p.tool_response.originalFile, $t.content]
         elif $p.tool_name == "Write" and $p.tool_response.type == "create" and ($t.content | type) == "string" then ["", $t.content]
         elif ($t.old_string | type) == "string" and ($t.new_string | type) == "string" then [$t.old_string, $t.new_string]
         elif ($t.edits | type) == "array" and ($t.edits | length) > 0 and all($t.edits[]; (.old_string | type) == "string" and (.new_string | type) == "string") then [$t.edits | map(.old_string) | join("\n"), ($t.edits | map(.new_string) | join("\n"))]
         elif ($p | has("tool_name")) or ($t | has("edits") or has("old_string") or has("new_string") or has("content")) then ["", ""]
         else [] end) as $c
        | if ($c | length) == 2 then
            ($c[0] | [scan("\\b(?:export function\\s+|export const\\s+|pub fn\\s+|def\\s+|func\\s+|function\\s+|public\\s+(?:[\\w$.,<>\\[\\]?]+\\s+)*(?=[\\w$]+\\s*\\())([A-Za-z_$][A-Za-z0-9_$]*)") | .[0]]) as $old
            | ($c[1] | [scan("\\b(?:export function\\s+|export const\\s+|pub fn\\s+|def\\s+|func\\s+|function\\s+|public\\s+(?:[\\w$.,<>\\[\\]?]+\\s+)*(?=[\\w$]+\\s*\\())([A-Za-z_$][A-Za-z0-9_$]*)") | .[0]]) as $new
            | [$f, ([$new[] | select(. as $id | ($old | index($id)) == null)] | length > 0)] | @tsv
          else [$f, ""] | @tsv end
      end' 2>/dev/null || true)
  FILE=${EVENT%%$'\t'*}
  EVENT_HINT=${EVENT#*$'\t'}
elif command -v python3 &>/dev/null; then
  EVENT=$(printf '%s' "$INPUT" | python3 -c '
import json, re, sys
p = json.load(sys.stdin)
if not isinstance(p, dict): sys.exit(0)
t = p.get("tool_input", p)
if "tool_input" in p and not isinstance(t, dict): sys.exit(0)
if not isinstance(t, dict): sys.exit(0)
if "tool_input" in p and "file_path" in p and "file_path" in t and p["file_path"] != t["file_path"]: sys.exit(0)
path = t.get("file_path", t.get("file", ""))
if not isinstance(path, str): sys.exit(0)
response = p.get("tool_response")
if p.get("tool_name") == "Write":
    if isinstance(response, dict) and isinstance(response.get("originalFile"), str) and isinstance(t.get("content"), str):
        old, new = response["originalFile"], t["content"]
    elif isinstance(response, dict) and response.get("type") == "create" and isinstance(t.get("content"), str):
        old, new = "", t["content"]
    else:
        old, new = "", ""
elif isinstance(t.get("old_string"), str) and isinstance(t.get("new_string"), str):
    old, new = t["old_string"], t["new_string"]
elif isinstance(t.get("edits"), list) and t["edits"] and all(isinstance(e, dict) and isinstance(e.get("old_string"), str) and isinstance(e.get("new_string"), str) for e in t["edits"]):
    old = "\n".join(e["old_string"] for e in t["edits"])
    new = "\n".join(e["new_string"] for e in t["edits"])
elif "tool_name" in p or any(k in t for k in ("old_string", "new_string", "edits", "content")):
    old, new = "", ""
else:
    old, new = None, None
decl = re.compile(r"\b(?:export function\s+|export const\s+|pub fn\s+|def\s+|func\s+|function\s+|public\s+(?:[\w$.,<>\[\]?]+\s+)*(?=[\w$]+\s*\())([A-Za-z_$][A-Za-z0-9_$]*)")
added = old is not None and bool(set(decl.findall(new)) - set(decl.findall(old)))
print(path + "\t" + (("true" if added else "false") if old is not None else ""))
' 2>/dev/null || true)
  FILE=${EVENT%%$'\t'*}
  EVENT_HINT=${EVENT#*$'\t'}
else
  FILE=""
fi

[ -z "$FILE" ] && exit 0
[[ "$FILE" =~ ^[a-zA-Z0-9_./@:\ -]+$ ]] || exit 0

case "$FILE" in
  *.js|*.jsx|*.ts|*.tsx|*.py|*.rs|*.go|*.java|*.rb|*.php|*.cs|*.swift)
    if [ "$EVENT_HINT" = "true" ]; then
      echo '{"message":"New public function — consider adding a test."}'
    elif [ -z "$EVENT_HINT" ]; then
      DIFF=$(git diff HEAD -- "$FILE" 2>/dev/null || true)
      if echo "$DIFF" | grep -qE '^\+.*(export function |export const |pub fn |^def |public [a-zA-Z]|^func [A-Z]|function )'; then
        echo '{"message":"New public function — consider adding a test."}'
      fi
    fi
    exit 0
    ;;
  *) exit 0 ;;
esac
