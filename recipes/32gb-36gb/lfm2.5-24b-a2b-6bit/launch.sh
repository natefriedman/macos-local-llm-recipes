#!/usr/bin/env bash
set -euo pipefail

# LFM2.5-24B-A2B (`mlx-serve` `MLX 6-bit` · 128K) — mlx-serve (26.11.4)
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/LFM2.5-24B-A2B-MLX-6bit PORT=8080 MLX_SERVE_BIN=~/runtimes/mlx-serve-26.11.4/mlx-serve-macos-arm64/mlx-serve

MODEL_DIR="${MODEL_DIR:-$HOME/models/LFM2.5-24B-A2B-MLX-6bit}"
MODEL_TARGET="$MODEL_DIR"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
MLX_SERVE_BIN="${MLX_SERVE_BIN:-$HOME/runtimes/mlx-serve-26.11.4/mlx-serve-macos-arm64/mlx-serve}"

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
  --model "$MODEL_TARGET"
  --serve
  --host "$HOST"
  --port "$PORT"
  --ctx-size
  131072
  --no-pld
  --no-plugins
  --warmup-full
  --prefix-cache-entries
  0
  --log-file
  off
)

if (( PRINT_ONLY )); then
  printf 'HF_HUB_OFFLINE=1 '
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$MLX_SERVE_BIN" ]] || {
  echo "Missing mlx-serve binary at $MLX_SERVE_BIN. See engines/mlx-serve.md." >&2
  exit 1
}
[[ -d "$MODEL_TARGET" ]] || {
  echo "Missing model target: $MODEL_TARGET" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $MLX_SERVE_BIN and $MODEL_TARGET verified."
  exit 0
fi

STATE_HOME="$HOME/.cache/macos-llm-recipes/mlx-serve/lfm2.5-24b-a2b-6bit/home"
mkdir -p "$STATE_HOME/.mlx-serve"
python3 - "$MODEL_TARGET" "$STATE_HOME/.mlx-serve/model-settings.json" <<'PY'
import json, os, pathlib, sys
m, out = sys.argv[1], pathlib.Path(sys.argv[2])
entry = {"chat_template_kwargs": {"enable_thinking": True}}
out.write_text(json.dumps({m: entry, os.path.realpath(m): entry}, indent=2) + "\n", encoding="utf-8")
PY
export HOME="$STATE_HOME"

export HF_HUB_OFFLINE=1
echo "Starting LFM2.5-24B-A2B-MLX-6bit on http://$HOST:$PORT/v1 (mlx-serve 26.11.4)..."
exec "${CMD[@]}"
