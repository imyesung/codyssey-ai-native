#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
python3 -B "$base/tests/test_files.py"
python3 -B "$base/tests/test_public_covers.py"
python3 -B "$base/tests/test_recovery_policy.py"
python3 -B "$base/tests/test_copa_cover_trial.py"
test -f "$base/node-red/node_modules/node-red/red.js" || {
  printf 'Node-RED dependencies missing. Install from node-red/package-lock.json first.\n' >&2
  exit 2
}
(cd -- "$base/node-red" && npm test)
python3 -B "$base/tests/test_copa_node.py"
