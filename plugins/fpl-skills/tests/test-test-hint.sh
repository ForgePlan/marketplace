#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
HOOK="$ROOT/plugins/fpl-skills/hooks/scripts/test-hint.sh"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin"
for cmd in cat grep basename; do ln -s "$(type -P "$cmd")" "$TMP/bin/$cmd"; done
cat > "$TMP/bin/git" <<'EOF'
#!/bin/sh
printf '%s\n' '+export function existing() {}'
EOF
chmod +x "$TMP/bin/git"

check() {
  local parser=$1 label=$2 payload=$3 expected=$4 output
  output=$(printf '%s' "$payload" | PATH="$TMP/bin" /bin/bash "$HOOK" 2>&1) || {
    echo "FAIL [$parser] $label: nonzero exit ($?)" >&2
    exit 1
  }
  if [[ "$expected" == hint && "$output" != *'consider adding a test'* ]] || [[ "$expected" == silent && -n "$output" ]]; then
    echo "FAIL [$parser] $label: output=$output" >&2
    exit 1
  fi
}

for parser in jq python3; do
  command -v "$parser" >/dev/null 2>&1 || { echo "SKIP $parser unavailable"; continue; }
  rm -f "$TMP/bin/jq" "$TMP/bin/python3"
  ln -s "$(type -P "$parser")" "$TMP/bin/$parser"
  check "$parser" "legacy path-only fallback" '{"tool_input":{"file_path":"source.ts"}}' hint
  check "$parser" "new Edit declaration" '{"tool_name":"Edit","tool_input":{"file_path":"source.ts","old_string":"const value = 1;","new_string":"export function added() {}"}}' hint
  check "$parser" "unrelated Edit despite prior declaration" '{"tool_name":"Edit","tool_input":{"file_path":"source.ts","old_string":"const value = 1;","new_string":"const value = 2;"}}' silent
  check "$parser" "function body-only edit" '{"tool_name":"Edit","tool_input":{"file_path":"source.ts","old_string":"export function existing() { return 1; }","new_string":"export function existing() { return 2; }"}}' silent
  check "$parser" "MultiEdit new declaration" '{"tool_name":"MultiEdit","tool_input":{"file_path":"source.ts","edits":[{"old_string":"const value=1","new_string":"const value=2"},{"old_string":"","new_string":"export function added() {}"}]}}' hint
  check "$parser" "Write create" '{"tool_name":"Write","tool_input":{"file_path":"source.ts","content":"export function added() {}"},"tool_response":{"type":"create"}}' hint
  check "$parser" "Write update same declaration" '{"tool_name":"Write","tool_input":{"file_path":"source.ts","content":"export function existing() { return 2; }"},"tool_response":{"type":"update","originalFile":"export function existing() { return 1; }"}}' silent
  check "$parser" "unknown Write does not use cumulative diff" '{"tool_name":"Write","tool_input":{"file_path":"source.ts","content":"const value=2"},"tool_response":{"type":"update"}}' silent
  check "$parser" "typed Edit missing strings does not use cumulative diff" '{"tool_name":"Edit","tool_input":{"file_path":"source.ts"}}' silent
  check "$parser" "untyped content-only payload does not use cumulative diff" '{"tool_input":{"file_path":"source.ts","content":"const value=2"}}' silent
  check "$parser" "Java method added beside existing method" '{"tool_name":"Edit","tool_input":{"file_path":"source.java","old_string":"public int existing() { return 1; }","new_string":"public int existing() { return 1; }\npublic int added() { return 2; }"}}' hint
  check "$parser" "Java same method edit stays quiet" '{"tool_name":"Edit","tool_input":{"file_path":"source.java","old_string":"public int existing() { return 1; }","new_string":"public int existing() { return 2; }"}}' silent
  check "$parser" "non-object tool_input is rejected" '{"tool_input":"bad","file_path":"source.ts"}' silent
  check "$parser" "conflicting root and nested paths are rejected" '{"file_path":"other.ts","tool_input":{"file_path":"source.ts"}}' silent
  check "$parser" "malformed Edit does not use cumulative diff" '{"tool_name":"Edit","tool_input":{"file_path":"source.ts","old_string":42,"new_string":"export function added() {}"}}' silent
  check "$parser" "malformed JSON stays quiet" '{"tool_name":"Edit"' silent
  echo "PASS $parser"
done
