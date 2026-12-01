#!/usr/bin/env bash
set -euo pipefail

# Welp-35B-A3B (`GGUF` · 256K) — llama.cpp (b12600+)
# Usage: ./launch.sh [--headless] [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/welp-35b-a3b PORT=8080 LLAMA_SERVER=llama-server

MODEL_DIR="${MODEL_DIR:-$HOME/models/welp-35b-a3b}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
MODEL_PATH="$MODEL_DIR/Welp-35B-A3B.gguf"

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
  262144
  -np
  1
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
  4096
  -ub
  2048
  --no-mmproj
  --poll
  0
  --jinja
  --reasoning-format
  deepseek
  --reasoning-budget
  3072
  --reasoning-budget-message
  'Conclude thinking now and provide the final answer.'
  --alias Welp-35B-A3B-GGUF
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
  echo "Starting Welp-35B-A3B-GGUF — open http://$HOST:$PORT in Safari or Chrome once loaded!"
fi
exec "${CMD[@]}"
