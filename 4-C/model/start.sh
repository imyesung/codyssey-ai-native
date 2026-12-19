#!/usr/bin/env bash
set -euo pipefail
umask 077
here="$(cd "$(dirname "$0")" && pwd)"
cache="${C_MODEL_CACHE:-${XDG_CACHE_HOME:-$HOME/.cache}/aigo-4c}"
qdir="${C_QWEN_DIR:-$cache/text/installed}"
sdir="${C_IMAGE_DIR:-$cache/image}"
case "${1:-}" in
  prepare)
    if [[ "$(uname -s)-$(uname -m)" != Linux-x86_64 ]]; then
      echo '자동 설치는 Linux x86_64에서 실행합니다. 다른 환경은 setup.md를 확인하세요.' >&2
      exit 1
    fi
    mkdir -p "$cache/text"
    if [[ ! -d "$cache/text/node_modules/tripilot-runtime" ]]; then
      npm install --prefix "$cache/text" --no-audit --no-fund --ignore-scripts tripilot-runtime@0.1.0-alpha.1
    fi
    python3 -B "$here/prepare_model.py" "$cache/text/node_modules" "$qdir"
    python3 -B "$here/download_model.py" "$qdir"
    python3 -B "$here/prepare_image.py" "$sdir"
    ;;
  text)
    exec "$qdir/llama-b11541/llama-server" --model "$qdir/Qwen3.5-4B-Q4_K_M.gguf" \
      --host 127.0.0.1 --port 18951 --alias aigo-editor --parallel 1 --threads 2 --threads-batch 3 \
      --load-mode none --poll 0 --no-warmup --ctx-size 4096 --reasoning off --chat-template-kwargs '{"enable_thinking":false}' --reasoning-budget 0 \
      --sleep-idle-seconds 5 --no-webui
    ;;
  image)
    export LD_LIBRARY_PATH="$sdir${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    mkdir -p "$cache/previews"
    exec "$sdir/sd-server" --listen-ip 127.0.0.1 --listen-port 18952 --model "$sdir/DreamShaper8_LCM.safetensors" \
      --threads 3 --weight-residency-ttl 0 --mmap --no-media-view --disable-image-metadata \
      --vae-tiling --vae-tile-size 384x384 --vae-tile-overlap 0.125 --steps 5 --cfg-scale 1.0 \
      --sampling-method lcm --scheduler lcm --output-dir "$cache/previews"
    ;;
  *) echo '사용법  bash model/start.sh prepare, text, image 중 하나' >&2; exit 2 ;;
esac
