#!/usr/bin/env bash
set -euo pipefail

# Nemotron-3.5-Bolt-E4B (`oMLX 0.8.4` 4-bit · `32K + TQ4` KV) — oMLX 0.8.4 for 8 GB+ Apple Silicon
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit PORT=8080 THINKING_BUDGET=2048

MODEL_DIR="${MODEL_DIR:-$HOME/models/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit}"
OMLX_VENV="${OMLX_VENV:-$HOME/runtimes/omlx-0.8.4/venv}"
OMLX_BIN="${OMLX_BIN:-$OMLX_VENV/bin/omlx}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
STATE_DIR="${STATE_DIR:-$HOME/.cache/macos-llm-recipes/omlx-0.8.4/nemotron-3.5-bolt-e4b-8gb}"
THINKING_BUDGET="${THINKING_BUDGET:-2048}"
SERVED_NAME=NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit

CHECK_ONLY=0
PRINT_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --check) CHECK_ONLY=1 ;;
    --print-command) PRINT_ONLY=1 ;;
    *) echo "Usage: $0 [--check] [--print-command]" >&2; exit 2 ;;
  esac
done

MODEL_ROOT="$STATE_DIR/model-root"
CMD=(
  "$OMLX_BIN" serve
  --base-path "$STATE_DIR"
  --model-dir "$MODEL_ROOT"
  --no-hf-cache
  --no-cache
  --headless
  --host "$HOST"
  --port "$PORT"
  --max-concurrent-requests "1"
  --memory-guard off
)

if (( PRINT_ONLY )); then
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$OMLX_BIN" ]] || {
  echo "Missing oMLX 0.8.4 binary at $OMLX_BIN. See engines/omlx.md." >&2
  exit 1
}
[[ -d "$MODEL_DIR" ]] || {
  echo "Missing model directory: $MODEL_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

mkdir -p "$STATE_DIR/tmp" "$STATE_DIR/cache" "$STATE_DIR/hf" "$MODEL_ROOT"
find "$MODEL_ROOT" -mindepth 1 -maxdepth 1 ! -name "$SERVED_NAME" -exec rm -rf {} +
ln -sfn "$MODEL_DIR" "$MODEL_ROOT/$SERVED_NAME"

export THINKING_BUDGET
python3 - "$STATE_DIR/model_settings.json" "$SERVED_NAME" <<'PY'
import json, os, pathlib, sys
out_path, served = pathlib.Path(sys.argv[1]), sys.argv[2]
settings = {
    "max_context_window": 32768,
    "max_tokens": 32768,
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 64,
    "force_sampling": False,
    "enable_thinking": True,
    "thinking_budget_enabled": False,
    "model_type_override": "llm",
    "turboquant_kv_enabled": True,
    "turboquant_kv_scheme": "turboquant",
    "turboquant_kv_bits": 4,
    "turboquant_skip_last": True,
    "a8_prefill_enabled": False,
    "qwen35_ane_prefill_enabled": False,
    "mtp_enabled": False,
    "is_pinned": True,
    "is_default": True,
}
tb = int(os.environ.get("THINKING_BUDGET", "0"))
if tb > 0:
    settings["thinking_budget_enabled"] = True
    settings["thinking_budget_tokens"] = tb
doc = {"version": 3, "models": {served: settings}}
out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
PY

if (( CHECK_ONLY )); then
  echo "OK: oMLX 0.8.4, $MODEL_DIR, and $STATE_DIR/model_settings.json verified."
  exit 0
fi

export TMPDIR="$STATE_DIR/tmp"
export XDG_CACHE_HOME="$STATE_DIR/cache"
export HF_HOME="$STATE_DIR/hf"
export HF_HUB_OFFLINE=1
export OMLX_MARKITDOWN_ENABLED=false
export OMLX_MARKITDOWN_EXPOSE_MODEL=false
export PYTHONNOUSERSITE=1

echo "Starting NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit on http://$HOST:$PORT/v1 (oMLX 0.8.4, 32K + TQ4 KV, thinking_budget=$THINKING_BUDGET)..."
exec "${CMD[@]}"
