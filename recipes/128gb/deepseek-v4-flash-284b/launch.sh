#!/usr/bin/env bash
set -euo pipefail

# DeepSeek-V4-Flash 0731 284B (`mlx-serve` `ds4` `IQ2XXS` · 128K) — mlx-serve (26.11.4 (embedded `ds4` Metal engine))
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/deepseek-v4-flash-0731 PORT=8080 MLX_SERVE_BIN=~/runtimes/mlx-serve-26.11.4/mlx-serve-macos-arm64/mlx-serve

MODEL_DIR="${MODEL_DIR:-$HOME/models/deepseek-v4-flash-0731}"
MODEL_TARGET="$MODEL_DIR/DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731.gguf"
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
  --engine
  ds4
  --no-ds4-mtp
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
[[ -s "$MODEL_TARGET" ]] || {
  echo "Missing model target: $MODEL_TARGET" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: $MLX_SERVE_BIN and $MODEL_TARGET verified."
  exit 0
fi

STATE_HOME="$HOME/.cache/macos-llm-recipes/mlx-serve/deepseek-v4-flash-284b/home"
mkdir -p "$STATE_HOME/.mlx-serve"
python3 - "$MODEL_TARGET" "$STATE_HOME/.mlx-serve/model-settings.json" <<'PY'
import json, os, pathlib, sys
m, out = sys.argv[1], pathlib.Path(sys.argv[2])
entry = {"chat_template_kwargs": {"enable_thinking": True}}
out.write_text(json.dumps({m: entry, os.path.realpath(m): entry}, indent=2) + "\n", encoding="utf-8")
PY
export HOME="$STATE_HOME"

export HF_HUB_OFFLINE=1
echo "Starting DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731 on http://$HOST:$PORT/v1 (mlx-serve 26.11.4 (embedded `ds4` Metal engine))..."
exec "${CMD[@]}"
