#!/usr/bin/env bash
set -euo pipefail

# Inkling-2-Mini (`EXL3 2.49 bpw` + `DFlash2` · 256K) — TensorFold (1.3.7 (`inkling2-exl3` @ `438a2ced`))
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/Inkling-2-Mini-EXL3 PORT=8080 TENSORFOLD_BIN=~/runtimes/tensorfold/zig-out/native/bin/tensorfold-native

MODEL_DIR="${MODEL_DIR:-$HOME/models/Inkling-2-Mini-EXL3}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
TENSORFOLD_BIN="${TENSORFOLD_BIN:-$HOME/runtimes/tensorfold/zig-out/native/bin/tensorfold-native}"

CHECK_ONLY=0
PRINT_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=1 ;;
    --print-command) PRINT_ONLY=1 ;;
    *) echo "Usage: $0 [--check] [--print-command]" >&2; exit 2 ;;
  esac
done

CMD=(
  "$TENSORFOLD_BIN"
  serve
  "$MODEL_DIR"
  --host "$HOST"
  --port "$PORT"
  --name
  Inkling-2-Mini-EXL3
  --context
  262144
  --parallel
  1
  --thinking-budget
  3072
  --prompt-cache-gib
  0
  --no-update-check
)

if (( PRINT_ONLY )); then
  printf 'HF_HUB_OFFLINE=1 '
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$TENSORFOLD_BIN" ]] || {
  echo "Missing tensorfold-native binary at $TENSORFOLD_BIN. See engines/tensorfold.md." >&2
  exit 1
}
[[ -d "$MODEL_DIR" ]] || {
  echo "Missing model directory: $MODEL_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $TENSORFOLD_BIN and $MODEL_DIR verified."
  exit 0
fi

export HF_HUB_OFFLINE=1
echo "Starting Inkling-2-Mini-EXL3 on http://$HOST:$PORT/v1 (TensorFold native Metal)..."
exec "${CMD[@]}"
