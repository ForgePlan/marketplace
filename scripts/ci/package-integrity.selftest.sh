#!/usr/bin/env bash
set -euo pipefail
CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec node --test "$CI_DIR/tests/package-integrity.test.js"
