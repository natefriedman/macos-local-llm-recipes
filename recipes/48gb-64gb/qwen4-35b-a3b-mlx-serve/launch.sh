#!/usr/bin/env bash
set -euo pipefail

# Qwen4-35B-A3B (`mlx-serve 26.12.2` `oQ4e-mtp` + Vision · 256K) — mlx-serve 26.12.2
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/Qwen4-35B-A3B-oQ4e-mtp CTX_SIZE=262144 PORT=8080 MLX_SERVE_BIN=~/runtimes/mlx-serve-26.12.2/mlx-serve-macos-arm64/mlx-serve

MODEL_DIR="${MODEL_DIR:-$HOME/models/Qwen4-35B-A3B-oQ4e-mtp}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
CTX_SIZE="${CTX_SIZE:-262144}"
REASONING_BUDGET="${REASONING_BUDGET:-3072}"
MLX_SERVE_BIN="${MLX_SERVE_BIN:-$HOME/runtimes/mlx-serve-26.12.2/mlx-serve-macos-arm64/mlx-serve}"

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
  "$MLX_SERVE_BIN"
  --model "$MODEL_DIR"
  --serve
  --host "$HOST"
  --port "$PORT"
  --ctx-size "$CTX_SIZE"
  --mtp
  --ple-gpu
  --no-pld
  --no-plugins
  --warmup-full
  --prefix-cache-entries 0
  --log-file off
  --reasoning-budget "$REASONING_BUDGET"
)

if (( PRINT_ONLY )); then
  printf 'HF_HUB_OFFLINE=1 '
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$MLX_SERVE_BIN" ]] || {
  echo "Missing mlx-serve 26.12.2 binary at $MLX_SERVE_BIN. See engines/mlx-serve.md." >&2
  exit 1
}
[[ -d "$MODEL_DIR" ]] || {
  echo "Missing model directory: $MODEL_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $MLX_SERVE_BIN and $MODEL_DIR verified (CTX_SIZE=$CTX_SIZE)."
  exit 0
fi

export HF_HUB_OFFLINE=1
echo "Starting Qwen4-35B-A3B-oQ4e-mtp on http://$HOST:$PORT/v1 (mlx-serve 26.12.2, ctx=$CTX_SIZE, vision=true)..."
exec "${CMD[@]}"
