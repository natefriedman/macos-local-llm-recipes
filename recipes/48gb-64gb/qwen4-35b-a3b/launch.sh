#!/usr/bin/env bash
set -euo pipefail

# Qwen4-35B-A3B (`Splash 1.8.0` `UD-Q4_K_M` + `DFlash2` · 128K int8 or 256K nvfp4) — Splash 1.8.0
# Usage: ./launch.sh [--check] [--print-command]
# Overrides: MODEL_DIR=~/models/qwen4-35b-a3b-ud-q4km DRAFT_DIR=~/models/incoai-Qwen4-35B-A3B-DFlash2 MAX_CONTEXT=128K KV_FORMAT="" PORT=8080

MODEL_DIR="${MODEL_DIR:-$HOME/models/qwen4-35b-a3b-ud-q4km}"
MODEL_FILE="${MODEL_FILE:-$MODEL_DIR/UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf}"
DRAFT_DIR="${DRAFT_DIR:-$HOME/models/incoai-Qwen4-35B-A3B-DFlash2}"
SPLASH_DIR="${SPLASH_DIR:-$HOME/runtimes/splash-1.8.0/splash-1.8.0-arm64-macos26}"
SPLASH_PY="${SPLASH_PY:-$SPLASH_DIR/python/bin/python3}"
MAX_CONTEXT="${MAX_CONTEXT:-128K}"
KV_FORMAT="${KV_FORMAT:-}"
THINKING_BUDGET="${THINKING_BUDGET:-3072}"
PORT="${PORT:-8080}"
HOST="${HOST:-127.0.0.1}"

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
  "$SPLASH_PY"
  -m install.launcher
  serve
  --model local/qwen4-35b-a3b
  --model-dir "$MODEL_FILE"
  --draft-model "$DRAFT_DIR"
  --offline
  --host "$HOST"
  --port "$PORT"
  --max-context "$MAX_CONTEXT"
  --ple-memory off
  --max-concurrent-requests 1
  --max-cache-disk 0
  --idle-release off
  --no-webui
)
if [[ -n "$KV_FORMAT" ]]; then
  CMD+=(--kv-format "$KV_FORMAT")
fi
if (( THINKING_BUDGET > 0 )); then
  CMD+=(--thinking-token-budget "$THINKING_BUDGET")
fi

if (( PRINT_ONLY )); then
  printf 'HF_HUB_OFFLINE=1 PYTHONPATH=%q ' "$SPLASH_DIR"
  printf '%q ' "${CMD[@]}"
  printf '\n'
  exit 0
fi

[[ -x "$SPLASH_PY" ]] || {
  echo "Missing Splash 1.8.0 Python runtime at $SPLASH_PY. See engines/splash.md." >&2
  exit 1
}
[[ -s "$MODEL_FILE" ]] || {
  echo "Missing GGUF shard: $MODEL_FILE" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}
[[ -d "$DRAFT_DIR" ]] || {
  echo "Missing DFlash2 drafter directory: $DRAFT_DIR" >&2
  echo "Download it first — see README.md in this folder." >&2
  exit 1
}

if (( CHECK_ONLY )); then
  echo "OK: Splash 1.8.0, $MODEL_FILE, and $DRAFT_DIR verified (MAX_CONTEXT=$MAX_CONTEXT, KV_FORMAT=${KV_FORMAT:-int8})."
  exit 0
fi

export HF_HUB_OFFLINE=1
export PYTHONPATH="$SPLASH_DIR"
echo "Starting Qwen4-35B-A3B (Splash 1.8.0, UD-Q4_K_M + DFlash2, MAX_CONTEXT=$MAX_CONTEXT, KV=${KV_FORMAT:-int8}) on http://$HOST:$PORT/v1..."
exec "${CMD[@]}"
