#!/usr/bin/env bash
set -euo pipefail

# Gemma 4 26B-A4B (`oMLX 0.8.4` `QAT4` + Vision + `VLM MTP` · 256K) — oMLX 0.8.4
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/gemma-4-26B-A4B-it-QAT-MLX-4bit PORT=8080 THINKING_BUDGET=3072

MODEL_DIR="${MODEL_DIR:-$HOME/models/gemma-4-26B-A4B-it-QAT-MLX-4bit}"
DRAFTER_DIR="${DRAFTER_DIR:-$HOME/models/gemma-4-26B-A4B-it-assistant}"
export DRAFTER_DIR
OMLX_VENV="${OMLX_VENV:-$HOME/runtimes/omlx-0.8.4/venv}"
OMLX_BIN="${OMLX_BIN:-$OMLX_VENV/bin/omlx}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
STATE_DIR="${STATE_DIR:-$HOME/.cache/macos-llm-recipes/omlx-0.8.4/gemma-4-26b-a4b-qat4}"
THINKING_BUDGET="${THINKING_BUDGET:-3072}"
SERVED_NAME=gemma-4-26B-A4B-it-QAT-MLX-4bit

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
settings = json.loads('{\n    "max_context_window": 262144,\n    "max_tokens": 262144,\n    "temperature": 1.0,\n    "top_p": 0.95,\n    "top_k": 64,\n    "enable_thinking": true,\n    "thinking_budget_enabled": true,\n    "thinking_budget_tokens": 3072,\n    "turboquant_kv_enabled": false,\n    "a8_prefill_enabled": false,\n    "mtp_enabled": false,\n    "dflash_enabled": false,\n    "vlm_mtp_enabled": true,\n    "is_pinned": true,\n    "is_default": true\n}')
tb = int(os.environ.get("THINKING_BUDGET", "0"))
if tb > 0:
    settings["thinking_budget_enabled"] = True
    settings["thinking_budget_tokens"] = tb
else:
    settings["thinking_budget_enabled"] = False
    settings.pop("thinking_budget_tokens", None)

settings['vlm_mtp_draft_model'] = os.path.abspath(os.path.expanduser(os.environ["DRAFTER_DIR"]))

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

echo "Starting gemma-4-26B-A4B-it-QAT-MLX-4bit on http://$HOST:$PORT/v1 (oMLX 0.8.4, thinking_budget=$THINKING_BUDGET)..."
exec "${CMD[@]}"
