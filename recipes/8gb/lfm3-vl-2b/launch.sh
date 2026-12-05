#!/usr/bin/env bash
set -euo pipefail

# LFM3-VL-2B (`QAD-Q4_0` · 125K Text Mode) — llama.cpp (b12843+) for 8 GB+ Apple Silicon
# Usage: ./launch.sh [--headless] [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/lfm3-vl-2b PORT=8080 LLAMA_SERVER=llama-server

MODEL_DIR="${MODEL_DIR:-$HOME/models/lfm3-vl-2b}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
REASONING_BUDGET="${REASONING_BUDGET:-2048}"
MODEL_PATH="$MODEL_DIR/LFM3-VL-2B-QAD-Q4_0.gguf"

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
  128000
  -np
  1
  -fit
  off
  -fa
  on
  -ctk
  q8_0
  -ctv
  q8_0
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
  --temp
  0.1
  --top-k
  50
  --repeat-penalty
  1.1
  --alias LFM3-VL-2B
  --metrics
  --host "$HOST"
  --port "$PORT"
)
if (( REASONING_BUDGET > 0 )); then
  CMD+=(--reasoning-budget "$REASONING_BUDGET" --reasoning-budget-message "Conclude thinking now and provide the final answer.")
fi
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
  echo "Starting LFM3-VL-2B (8 GB 125K text mode) — open http://$HOST:$PORT in Safari or Chrome once loaded!"
fi
exec "${CMD[@]}"
