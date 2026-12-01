#!/usr/bin/env bash
set -euo pipefail

# Nemotron-3.5-Bolt-E4B (`Q4_0` · `2×64K`) — llama.cpp (b12600 / b12843)
# Usage: ./launch.sh [--headless] [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/nemotron-3.5-bolt-e4b PORT=8080 LLAMA_SERVER=llama-server

MODEL_DIR="${MODEL_DIR:-$HOME/models/nemotron-3.5-bolt-e4b}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
MODEL_PATH="$MODEL_DIR/NVIDIA-Nemotron-3.5-Bolt-E4B-Q4_0.gguf"

HEADLESS=0
CHECK_ONLY=0
PRINT_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --headless) HEADLESS=1 ;;
    --check) CHECK_ONLY=1 ;;
    --print-command) PRINT_ONLY=1 ;;
    *) echo "Usage: $0 [--headless] [--check] [--print-command]" >&2; exit 2 ;;
  esac
done

CMD=(
  "$LLAMA_SERVER"
  -m "$MODEL_PATH"
  -c
  131072
  -np
  2
  -fit
  off
  -fa
  on
  -ctk
  f16
  -ctv
  f16
  -ngl
  999
  -b
  2048
  -ub
  512
  --no-mmproj
  --cache-ram
  0
  --poll
  0
  --jinja
  --chat-template-kwargs
  '{"enable_thinking":true}'
  --temp
  1.0
  --top-p
  0.95
  --top-k
  64
  --alias Nemotron-3.5-Bolt-E4B
  --metrics
  --host "$HOST"
  --port "$PORT"
)
if (( HEADLESS )); then
  CMD+=(--no-ui)
fi

if (( PRINT_ONLY )); then
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

command -v "$LLAMA_SERVER" >/dev/null 2>&1 || [[ -x "$LLAMA_SERVER" ]] || {
  echo "Missing llama-server binary ($LLAMA_SERVER). See engines/llama-cpp.md." >&2
  exit 1
}
[[ -s "$MODEL_PATH" ]] || {
  echo "Missing model file: $MODEL_PATH" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $LLAMA_SERVER and $MODEL_PATH verified."
  exit 0
fi

if (( ! HEADLESS )); then
  echo "Starting Nemotron-3.5-Bolt-E4B — open http://$HOST:$PORT in Safari or Chrome once loaded!"
fi
exec "${CMD[@]}"
