#!/usr/bin/env bash
set -euo pipefail

# Launch dual-server SpecVerify stack on a single 128 GB Mac:
#   - Drafter:  TensorFold Inkling-2-Mini-EXL3 (port 18094, --parallel 8)
#   - Verifier: oMLX 0.8.0 Qwen3.8-Flash-Next oQ4e (port 18080, c=4, TB=1500, TQ4 KV)
# Usage: ./launch-specverify.sh [--check]

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/../../.." && pwd)"

DRAFTER_PORT="${DRAFTER_PORT:-18094}"
VERIFIER_PORT="${VERIFIER_PORT:-18080}"
DRAFTER_DIR="${DRAFTER_DIR:-$HOME/models/Inkling-2-Mini-EXL3}"
VERIFIER_DIR="${VERIFIER_DIR:-$HOME/models/Qwen3.8-Flash-Next-oQ4e-mtp}"
TENSORFOLD_BIN="${TENSORFOLD_BIN:-$HOME/runtimes/tensorfold/zig-out/native/bin/tensorfold-native}"
OMLX_BIN="${OMLX_BIN:-$HOME/runtimes/omlx-0.8.0/venv/bin/omlx}"

CHECK_ONLY=0
if [[ "${1:-}" == "--check" ]]; then
  CHECK_ONLY=1
elif [[ -n "${1:-}" ]]; then
  echo "Usage: $0 [--check]" >&2
  exit 2
fi

[[ -x "$TENSORFOLD_BIN" ]] || { echo "Missing TensorFold binary: $TENSORFOLD_BIN" >&2; exit 1; }
[[ -x "$OMLX_BIN" ]] || { echo "Missing oMLX 0.8.0 binary: $OMLX_BIN" >&2; exit 1; }
[[ -d "$DRAFTER_DIR" ]] || { echo "Missing drafter weights: $DRAFTER_DIR" >&2; exit 1; }
[[ -d "$VERIFIER_DIR" ]] || { echo "Missing verifier weights: $VERIFIER_DIR" >&2; exit 1; }

if (( CHECK_ONLY )); then
  echo "OK: Both SpecVerify runtimes and weight directories verified."
  exit 0
fi

PIDS=()
cleanup() {
  for pid in "${PIDS[@]:-}"; do
    kill "$pid" 2>/dev/null || true
  done
}
trap cleanup EXIT INT TERM

echo "[1/2] Starting TensorFold Inkling-2-Mini-EXL3 drafter on 127.0.0.1:$DRAFTER_PORT (c=8)..."
HF_HUB_OFFLINE=1 "$TENSORFOLD_BIN" serve "$DRAFTER_DIR" \
  --host 127.0.0.1 --port "$DRAFTER_PORT" \
  --name Inkling-2-Mini-EXL3 --context 131072 --parallel 8 \
  --prompt-cache-gib 0 --no-update-check &
PIDS+=($!)

echo "[2/2] Starting oMLX 0.8.0 Qwen3.8-Flash-Next verifier on 127.0.0.1:$VERIFIER_PORT (c=4, TB=1500)..."
MODEL_DIR="$VERIFIER_DIR" PORT="$VERIFIER_PORT" CONCURRENCY=4 TURBOQUANT_KV=1 THINKING_BUDGET=1500 \
  "$REPO_ROOT/recipes/128gb/qwen3.8-flash-next/launch.sh" &
PIDS+=($!)

echo "SpecVerify dual servers running. Press Ctrl+C to stop both."
wait
