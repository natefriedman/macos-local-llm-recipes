#!/usr/bin/env bash
set -euo pipefail

# Nemotron-3.5-Lightning-30B-A3B (`TensorFold 1.4.2` MLX 4-bit + MTP · 256K) — TensorFold v1.4.2
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/Nemotron-3.5-Lightning-30B-4bit PORT=8080 TENSORFOLD_BIN=~/runtimes/tensorfold-1.4.2/tensorfold-1.4.2-macos-arm64/bin/tensorfold-native

MODEL_DIR="${MODEL_DIR:-$HOME/models/Nemotron-3.5-Lightning-30B-4bit}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
THINKING_BUDGET="${THINKING_BUDGET:-4096}"
TENSORFOLD_BIN="${TENSORFOLD_BIN:-$HOME/runtimes/tensorfold-1.4.2/tensorfold-1.4.2-macos-arm64/bin/tensorfold-native}"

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
  NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit
  --context
  262144
  --parallel
  1
  --thinking
  --thinking-budget
  "$THINKING_BUDGET"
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
echo "Starting NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit on http://$HOST:$PORT/v1 (TensorFold v1.4.2 native Metal)..."
exec "${CMD[@]}"
