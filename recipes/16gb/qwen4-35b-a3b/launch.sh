#!/usr/bin/env bash
set -euo pipefail

# Qwen4-35B-A3B (`UD-IQ1_S` + SSD-Lazy PLE + `RB=2048` · 128K) — llama.cpp (b13007+)
# Usage: ./launch.sh [--headless] [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/qwen4-35b-a3b-ud-iq1s PORT=8080 LLAMA_SERVER=llama-server REASONING_BUDGET=2048

MODEL_DIR="${MODEL_DIR:-$HOME/models/qwen4-35b-a3b-ud-iq1s}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
LLAMA_SERVER="${LLAMA_SERVER:-llama-server}"
REASONING_BUDGET="${REASONING_BUDGET:-2048}"
MODEL_PATH="$MODEL_DIR/UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf"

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
  1
  -fit
  off
  -fa
  on
  -ctk
  q4_0
  -ctv
  q4_0
  -ngl
  99
  -ot
  per_layer_token_embd=CPU
  --load-mode
  mmap
  --lazy-mode
  on
  -b
  2048
  -ub
  512
  --temp
  1.0
  --top-p
  0.95
  --top-k
  20
  --min-p
  0.0
  --presence-penalty
  0.0
  --no-mmproj
  --cache-ram
  0
  --poll
  0
  --jinja
  --alias
  Qwen4-35B-A3B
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
  echo "Missing llama-server binary ($LLAMA_SERVER). Requires llama.cpp b13007+. See engines/llama-cpp.md." >&2
  exit 1
}
[[ -s "$MODEL_PATH" ]] || {
  echo "Missing GGUF shard: $MODEL_PATH" >&2
  echo "Download both UD-IQ1_S shards first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $LLAMA_SERVER and $MODEL_PATH verified (REASONING_BUDGET=$REASONING_BUDGET)."
  exit 0
fi

if (( ! HEADLESS )); then
  echo "Starting Qwen4-35B-A3B (16 GB UD-IQ1_S, SSD-lazy PLE, RB=$REASONING_BUDGET) — open http://$HOST:$PORT in Safari or Chrome once loaded!"
fi
exec "${CMD[@]}"
