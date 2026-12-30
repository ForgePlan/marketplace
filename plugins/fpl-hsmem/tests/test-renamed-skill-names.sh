#!/usr/bin/env bash
set -euo pipefail

PLUGIN="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for skill in hindsight-bootstrap hindsight-diagnose; do
  skill_file="$PLUGIN/skills/$skill/SKILL.md"
  alias="$PLUGIN/.agents/skills/$skill"

  test -f "$skill_file"
  grep -Fxq "name: $skill" "$skill_file"
  test -L "$alias"
  test "$(readlink "$alias")" = "../../skills/$skill"
  test -f "$alias/SKILL.md"
done

test ! -e "$PLUGIN/skills/bootstrap"
test ! -e "$PLUGIN/skills/diagnose"
test ! -e "$PLUGIN/.agents/skills/bootstrap"
test ! -L "$PLUGIN/.agents/skills/bootstrap"
test ! -e "$PLUGIN/.agents/skills/diagnose"
test ! -L "$PLUGIN/.agents/skills/diagnose"

if grep -R -n -E '/fpl-hsmem:(bootstrap|diagnose)' \
  "$PLUGIN/README.md" "$PLUGIN/README-RU.md" "$PLUGIN/GETTING-STARTED.md" \
  "$PLUGIN/TROUBLESHOOTING.md" "$PLUGIN/USAGE.md" "$PLUGIN/skills"; then
  echo "legacy fpl-hsmem skill invocation remains" >&2
  exit 1
else
  grep_status=$?
  if [ "$grep_status" -ne 1 ]; then
    echo "grep failed while checking legacy skill invocations (status $grep_status)" >&2
    exit "$grep_status"
  fi
fi

echo "renamed skill names and aliases OK"
