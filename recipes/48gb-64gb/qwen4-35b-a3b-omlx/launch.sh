#!/usr/bin/env bash
set -euo pipefail

# Qwen4-35B-A3B (`oMLX 0.8.5` `oQ4e-mtp` + A8 Prefill + Vision · 128K) — oMLX 0.8.5
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/Qwen4-35B-A3B-oQ4e-mtp PORT=8080 THINKING_BUDGET=3072

MODEL_DIR="${MODEL_DIR:-$HOME/models/Qwen4-35B-A3B-oQ4e-mtp}"
OMLX_VENV="${OMLX_VENV:-$HOME/runtimes/omlx-0.8.5/venv}"
OMLX_BIN="${OMLX_BIN:-$OMLX_VENV/bin/omlx}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"
STATE_DIR="${STATE_DIR:-$HOME/.cache/macos-llm-recipes/omlx-0.8.5/qwen4-35b-a3b}"
THINKING_BUDGET="${THINKING_BUDGET:-3072}"
SERVED_NAME=Qwen4-35B-A3B-oQ4e-mtp

CACHE_MODE="${CACHE_MODE:-none}"   # none | hot8g | persistent
CONTEXT_TOKENS="${CONTEXT_TOKENS:-131072}"
TURBOQUANT_KV="${TURBOQUANT_KV:-0}"
A8_PREFILL="${A8_PREFILL:-1}"
CONCURRENCY="${CONCURRENCY:-1}"
CACHE_ARGS=(--no-cache)
case "$CACHE_MODE" in
  none) ;;
  hot8g)
    CACHE_ARGS=(--hot-cache-max-size 8GB)
    export OMLX_CACHE_ENABLED=1 OMLX_HOT_CACHE_ONLY=1 OMLX_GDN_SNAPSHOT_STORAGE=embedded
    ;;
  persistent)
    mkdir -p "$STATE_DIR/paged-ssd"
    CACHE_ARGS=(--hot-cache-max-size 4GB --paged-ssd-cache-dir "$STATE_DIR/paged-ssd" --paged-ssd-cache-max-size 16GB --hot-cache-write-through)
    export OMLX_CACHE_ENABLED=1 OMLX_HOT_CACHE_ONLY=0 OMLX_GDN_SNAPSHOT_STORAGE=embedded
    ;;
  *) echo "Unknown CACHE_MODE: $CACHE_MODE (expected: none|hot8g|persistent)" >&2; exit 2 ;;
esac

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
  "${CACHE_ARGS[@]}"
  --headless
  --host "$HOST"
  --port "$PORT"
  --max-concurrent-requests "$CONCURRENCY"
  --memory-guard off
)

if (( PRINT_ONLY )); then
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$OMLX_BIN" ]] || {
  echo "Missing oMLX 0.8.5 binary at $OMLX_BIN. See engines/omlx.md." >&2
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

export THINKING_BUDGET CONTEXT_TOKENS TURBOQUANT_KV A8_PREFILL
python3 - "$STATE_DIR/model_settings.json" "$SERVED_NAME" <<'PY'
import json, os, pathlib, sys
out_path, served = pathlib.Path(sys.argv[1]), sys.argv[2]
settings = {
    "max_context_window": int(os.environ.get("CONTEXT_TOKENS", "131072")),
    "max_tokens": int(os.environ.get("CONTEXT_TOKENS", "131072")),
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0.0,
    "presence_penalty": 0.0,
    "force_sampling": False,
    "enable_thinking": True,
    "thinking_budget_enabled": True,
    "thinking_budget_tokens": 3072,
    "turboquant_kv_enabled": False,
    "a8_prefill_enabled": os.environ.get("A8_PREFILL", "1") != "0",
    "mtp_enabled": True,
    "mtp_adaptive_max_depth": 6,
    "qwen4_ple_ssd_offload": False,
    "trust_remote_code": True,
    "is_pinned": True,
    "is_default": True,
}
tb = int(os.environ.get("THINKING_BUDGET", "3072"))
if tb > 0:
    settings["thinking_budget_enabled"] = True
    settings["thinking_budget_tokens"] = tb
else:
    settings["thinking_budget_enabled"] = False
    settings.pop("thinking_budget_tokens", None)

if os.environ.get("TURBOQUANT_KV", "0") == "1":
    settings.update({"turboquant_kv_enabled": True, "turboquant_kv_scheme": "turboquant", "turboquant_kv_bits": 4, "turboquant_skip_last": True})

doc = {"version": 2, "models": {served: settings}}
out_path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
PY

if (( CHECK_ONLY )); then
  echo "OK: oMLX 0.8.5, $MODEL_DIR, and $STATE_DIR/model_settings.json verified (thinking_budget=$THINKING_BUDGET)."
  exit 0
fi

export TMPDIR="$STATE_DIR/tmp"
export XDG_CACHE_HOME="$STATE_DIR/cache"
export HF_HOME="$STATE_DIR/hf"
export HF_HUB_OFFLINE=1
export OMLX_MARKITDOWN_ENABLED=false
export OMLX_MARKITDOWN_EXPOSE_MODEL=false
export PYTHONNOUSERSITE=1

echo "Starting Qwen4-35B-A3B-oQ4e-mtp on http://$HOST:$PORT/v1 (oMLX 0.8.5, ctx=$CONTEXT_TOKENS, thinking_budget=$THINKING_BUDGET)..."
exec "${CMD[@]}"
