#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cache="${AIGO_B_MODEL_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/aigo-qwen}"
mkdir -p "$cache"
if [[ ! -d "$cache/node_modules/tripilot-runtime" ]]; then
  npm install --prefix "$cache" --no-audit --no-fund --ignore-scripts tripilot-runtime@0.1.0-alpha.1
fi
python3 "$here/prepare_model.py" "$cache/node_modules" "$cache/installed"
python3 "$here/download_model.py" "$cache/installed"
exec "$cache/installed/llama-b11541/llama-server" --model "$cache/installed/Qwen3-4B-Instruct-2507-Q4_K_M.gguf" \
  --host 127.0.0.1 --port 1885 --alias aigo-editor --parallel 1 --threads 3 --ctx-size 8192 \
  --reasoning off --reasoning-budget 0
