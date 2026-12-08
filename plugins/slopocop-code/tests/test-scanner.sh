#!/usr/bin/env bash
# Discovered by both CI and scripts/validate-all-plugins.sh.
set -euo pipefail
PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1
exec python3 "$PLUGIN_ROOT/skills/code-slop/scripts/tests/test_scan.py"
