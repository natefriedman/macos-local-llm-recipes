#!/usr/bin/env bash
set -euo pipefail

# Gemma 4 26B-A4B (`mlx-serve 26.12.1+` `QAT4` + Vision + Drafter · 256K) — mlx-serve 26.12.1+
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/gemma-4-26B-A4B-it-QAT-MLX-4bit DRAFT_DIR=~/models/gemma-4-26B-A4B-it-assistant REASONING_BUDGET=3072 PORT=8080

MODEL_DIR="${MODEL_DIR:-$HOME/models/gemma-4-26B-A4B-it-QAT-MLX-4bit}"
DRAFT_DIR="${DRAFT_DIR:-$HOME/models/gemma-4-26B-A4B-it-assistant}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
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
  --drafter "$DRAFT_DIR"
  --serve
  --host "$HOST"
  --port "$PORT"
  --ctx-size 262144
  --no-pld
  --warmup-full
  --prefix-cache-entries 0
  --log-file off
)
if (( REASONING_BUDGET > 0 )); then
  CMD+=(--reasoning-budget "$REASONING_BUDGET")
fi

if (( PRINT_ONLY )); then
  printf 'HF_HUB_OFFLINE=1 '
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$MLX_SERVE_BIN" ]] || {
  echo "Missing mlx-serve 26.12.1+ binary at $MLX_SERVE_BIN. See engines/mlx-serve.md." >&2
  exit 1
}
[[ -d "$MODEL_DIR" ]] || {
  echo "Missing model directory: $MODEL_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}
[[ -d "$DRAFT_DIR" ]] || {
  echo "Missing assistant drafter directory: $DRAFT_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $MLX_SERVE_BIN, $MODEL_DIR, and $DRAFT_DIR verified (REASONING_BUDGET=$REASONING_BUDGET)."
  exit 0
fi

STATE_HOME="$HOME/.cache/macos-llm-recipes/mlx-serve/gemma-4-26b-a4b/home"
mkdir -p "$STATE_HOME/.mlx-serve"
python3 - "$MODEL_DIR" "$STATE_HOME/.mlx-serve/model-settings.json" <<'PY'
import json, os, pathlib, sys
m, out = sys.argv[1], pathlib.Path(sys.argv[2])
entry = {"chat_template_kwargs": {"enable_thinking": True}}
out.write_text(json.dumps({m: entry, os.path.realpath(m): entry}, indent=2) + "\n", encoding="utf-8")
PY
export HOME="$STATE_HOME"
export HF_HUB_OFFLINE=1

echo "Starting Gemma 4 26B-A4B QAT4 on http://$HOST:$PORT/v1 (mlx-serve, vision=true, reasoning_budget=$REASONING_BUDGET)..."
exec "${CMD[@]}"
