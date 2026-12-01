#!/usr/bin/env bash
set -euo pipefail

# Gemma 4 12B (`QAT Q4_0` + `Q4 MTP2` · `2×64K`) — llama.cpp (b12600+)
# Usage: ./launch.sh [--headless] [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/gemma-4-12b-qat PORT=8080 LLAMA_SERVER=llama-server

MODEL_DIR="${MODEL_DIR:-$HOME/models/gemma-4-12b-qat}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
MODEL_PATH="$MODEL_DIR/gemma-4-12b-it-qat-q4_0.gguf"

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
  --model-draft "$MODEL_DIR/mtp-gemma-4-12B-it-Q4_0.gguf"
  -c
  131072
  -np
  2
  --spec-type
  draft-mtp
  --spec-draft-n-max
  2
  --spec-draft-ngl
  999
  --spec-draft-type-k
  q4_0
  --spec-draft-type-v
  q4_0
  -fit
  off
  -fa
  on
  -ctk
  q4_0
  -ctv
  q4_0
  -ngl
  999
  -b
  256
  -ub
  128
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
  --alias Gemma-4-12B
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
  echo "Starting Gemma-4-12B — open http://$HOST:$PORT in Safari or Chrome once loaded!"
fi
exec "${CMD[@]}"
