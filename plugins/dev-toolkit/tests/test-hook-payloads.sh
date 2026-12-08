#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/../../.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin"
for cmd in cat grep basename; do ln -s "$(type -P "$cmd")" "$TMP/bin/$cmd"; done
cat > "$TMP/bin/git" <<'EOF'
#!/bin/sh
printf '%s\n' '+export function example() {}'
EOF
chmod +x "$TMP/bin/git"

check() {
  local script=$1 input=$2 expected_status=$3 expected_text=$4 output status
  status=0
  output=$(printf '%s' "$input" | PATH="$TMP/bin" CLAUDE_PLUGIN_ROOT="$TMP/missing" /bin/bash "$ROOT/$script" 2>&1) || status=$?
  if [[ "$status" != "$expected_status" || "$output" != *"$expected_text"* ]] || { [[ -z "$expected_text" && -n "$output" ]]; }; then
    printf 'FAIL %s: status=%s output=%s input=%s\n' "$script" "$status" "$output" "$input" >&2
    exit 1
  fi
}


# Match either safety renderer without evaluating any input as a shell command.
check_safety() {
  local script=$1 input=$2 expected=$3 output status=0
  output=$(printf '%s' "$input" | PATH="$TMP/bin" CLAUDE_PLUGIN_ROOT="$TMP/missing" /bin/bash "$ROOT/$script" 2>&1) || status=$?
  if [[ "$status" != "$expected" ]] || { [[ "$expected" == 2 && -z "$output" ]]; }; then
    printf 'FAIL %s: status=%s output=%s input=%s\n' "$script" "$status" "$output" "$input" >&2
    exit 1
  fi
}

for parser in jq python3; do
  if ! command -v "$parser" >/dev/null 2>&1; then
    printf 'SKIP %s unavailable\n' "$parser"
    continue
  fi
  rm -f "$TMP/bin/jq" "$TMP/bin/python3"
  ln -s "$(type -P "$parser")" "$TMP/bin/$parser"
  for script in plugins/dev-toolkit/hooks/scripts/safety-hook.sh plugins/fpl-skills/hooks/scripts/safety-hook.sh plugins/forgeplan-workflow/hooks/scripts/forge-safety-hook.sh plugins/fpl-skills/templates/hooks/forge-safety-hook.sh plugins/fpl-skills/templates/hooks/safety-hook.sh; do
    check_safety "$script" '{"tool_input":{"command":"git reset --hard"}}' 2
    check_safety "$script" '{"command":"git reset --hard"}' 2
    check_safety "$script" '{"tool_input":{"command":"echo safe"}}' 0
    check_safety "$script" '{"tool_name":"Read","tool_input":{}}' 0
    check_safety "$script" '{"tool_input":{"command":"echo safe"},"command":"git reset --hard"}' 2
    check_safety "$script" '{"tool_input":{"command":42}}' 2
    check_safety "$script" '{"tool_name":42,"tool_input":{"command":"echo safe"}}' 2
    check_safety "$script" '{"tool_input":' 2
  done
  for script in plugins/dev-toolkit/hooks/scripts/test-hint.sh plugins/fpl-skills/hooks/scripts/test-hint.sh; do
    check "$script" '{"tool_input":{"file_path":"source.ts"}}' 0 'consider adding a test'
    check "$script" '{"file_path":"source.ts"}' 0 'consider adding a test'
    check "$script" '{"tool_input":{"file_path":"notes.md"}}' 0 ''
    check "$script" '{"tool_input":' 0 ''
  done
  script=plugins/laws-of-ux/hooks/scripts/ux-hint.sh
  check "$script" '{"tool_input":{"file_path":"app.tsx"}}' 0 'UX reminder'
  check "$script" '{"file_path":"app.tsx"}' 0 'UX reminder'
  check "$script" '{"tool_input":{"file_path":"notes.md"}}' 0 ''
  check "$script" '{"tool_input":' 0 ''
  script=plugins/slopocop/hooks/scripts/slop-hint.sh
  check "$script" '{"tool_input":{"file_path":"notes.md"}}' 0 'slopocop:'
  check "$script" '{"file_path":"notes.md"}' 0 'slopocop:'
  check "$script" '{"tool_input":{"file_path":"app.ts"}}' 0 ''
  check "$script" '{"tool_input":' 0 ''
  script=plugins/forgeplan-orchestra/hooks/scripts/forge-sync-hint.sh
  check "$script" '{"tool_input":{"command":"forgeplan activate PRD-1"}}' 0 'Consider /sync'
  check "$script" '{"command":"forgeplan new note"}' 0 'Consider /sync'
  check "$script" '{"tool_input":{"command":"echo safe"}}' 0 ''
  check "$script" '{"tool_input":' 0 ''
  script=plugins/fpl-skills/templates/hooks/pre-pr-evidence-check.sh
  check_safety "$script" '{"tool_input":{"command":"echo safe"}}' 0
  check_safety "$script" '{"tool_input":' 2
  printf 'PASS %s payloads\n' "$parser"
done
