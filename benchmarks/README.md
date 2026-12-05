# Standalone Benchmark & Verification Suite (`macos-llm-bench`)

Every claim in this repository can be reproduced — or tested on **your own Apple Silicon Mac** — using this standalone, zero-bloat Python CLI. No external benchmark repositories are required to run our core hardware, readiness, intelligence, soak, and concurrency tests.

---

## Install

```bash
python3 -m venv .venv && source .venv/bin/activate

# Core suite (zero external dependencies — pure Python 3.10+ stdlib!)
pip install -e .

# Optional: add Apple MLX for the Metal bandwidth/GEMM hardware probe + pytest
pip install -e ".[metal,dev]"
```

---

## Available Benchmarks

| Command | What It Measures | Typical Runtime |
| :--- | :--- | :---: |
| `macos-llm-bench check` | **Read-only local server diagnostic (zero server launches, zero model-code execution):** auto-detects running Ollama, LM Studio, `llama.app`, `oMLX`, or `llama.cpp` servers and reports visible-answer health, first-visible-token latency, tool calling, same-pass speed (median + range), and `vm_stat` swap-out bytes. | ~30–90 sec |
| `macos-llm-bench metal` | Stabilized 32×256 MB Metal GPU memory bandwidth (`GB/s`) and 4K/8K FP16 GEMM (`TFLOP/s`), plus plain-English tier classification. | ~15 sec |
| `macos-llm-bench readiness --base-url ...` | **Standalone 6-gate macOS readiness check:** (1) `load`, (2) `chat`, (3) `separate reasoning`, (4) `tool calling`, (5) `long-context 3-needle recall`, (6) `decode speed >= 15 tok/s`, plus macOS swap growth. *(Inspired by Sybil Solutions' 6-gate rigor; zero external repo dependency.)* | 1–5 min |
| `macos-llm-bench track-b-16gb --base-url ...` | **Our 28-task 16 GB hard intelligence suite:** 8 macOS `sandbox-exec`-isolated Python coding tasks (hidden unit tests), 8 OpenAI tool-calling tasks, 8 exact math/logic problems, and 4 `16K–32K` long-context synthesis tasks (`0–100` composite). | 15–45 min |
| `macos-llm-bench track-b-frontier --base-url ...` | **Our 24-task Frontier v2 intelligence suite:** harder algorithmic Python tasks inside fail-closed macOS `sandbox-exec` workers with a Python AST anti-cheat grader, competition-style math, multi-turn tool workflows, and `64K–110K` multi-hop synthesis with uniform SSE streaming clocks. | 6–35 min |
| `macos-llm-bench soak --base-url ...` | Repeated long-context stress test over `--minutes N` monitoring speed drift, exact recall, and macOS swap growth (plus `--prefix-cache-replay` to measure cold vs. warm TTFT speedup!). | 10–20 min |
| `macos-llm-bench concurrency --base-url ...` | **`2client-hol`:** measures interactive short-prompt TTFT while a second client prefills a long prompt (plus verifies 3/3 recall!). **`parallel`:** measures `N`-client simultaneous uniform-clock aggregate tok/s. | 1–5 min |
| `macos-llm-bench cortheon --cortheon-dir ...` | Clean path-independent wrapper around unmodified [`ashhart/Cortheon`](https://github.com/ashhart/Cortheon) (`doctor`, `aime25`, `specverify`, `lcb32`, `bcb30`) with macOS swap telemetry. | 10–90 min |

---

## Quick Examples

```bash
# 0. Read-only check of your running Ollama, LM Studio, oMLX, or llama.cpp server
macos-llm-bench check --out results/my-mac-check.json

# Or inspect Mac hardware & localhost ports without running inference:
macos-llm-bench check --detect-only

# 1. Measure your Mac's actual Metal roofline
macos-llm-bench metal --out results/my-mac-metal.json

# 2. Verify any running local model server (6-gate readiness check)
macos-llm-bench readiness \
  --base-url http://127.0.0.1:8080/v1 \
  --context-tokens 16384 \
  --out results/readiness.json

# 3. Verify all 28 + 24 Track B tasks & graders offline (no live server needed!)
macos-llm-bench track-b-16gb --self-test
macos-llm-bench track-b-frontier --self-test

# 4. Score your running 16 GB or 24–128 GB model
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1 --family groot --out results/tb16.json
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1 --family qwen --seeds 42 --output-dir results/tb-frontier

# 5. Measure warm prefix-cache speedup or 10-minute stability soak
macos-llm-bench soak --base-url http://127.0.0.1:8080/v1 --prefix-cache-replay --context-tokens 32768
macos-llm-bench soak --base-url http://127.0.0.1:8080/v1 --minutes 10 --context-tokens 16384

# 6. Measure 2-client interactive TTFT under load or 4-client aggregate throughput
macos-llm-bench concurrency --base-url http://127.0.0.1:8080/v1 --mode 2client-hol --context-tokens 32768
macos-llm-bench concurrency --base-url http://127.0.0.1:8080/v1 --mode parallel --clients 4
```

---

## Proof Data & Automated Tests

- **[`results/m1-pro-16gb-summary.json`](results/m1-pro-16gb-summary.json)** — Sanitized machine-readable summary of our verified 16 GB M1 Pro baselines.
- **[`results/m5-max-128gb-summary.json`](results/m5-max-128gb-summary.json)** — Sanitized machine-readable summary of our verified 128 GB M5 Max baselines, Track B v2 frontier, and Cortheon results.
- Run the full offline test suite (validates every `recipe.json`, every `launch.sh`, both Track B self-tests, telemetry parsers, and the 6-gate readiness harness against a mock OpenAI server):
  ```bash
  # Zero-dependency run:
  python3 benchmarks/tests/test_suite.py

  # Or with pytest:
  pytest benchmarks/tests/
  ```

---

## Note on Upstream Sybil Solutions Qualification

Our standalone `readiness` check mirrors the 6-gate engineering discipline pioneered by **[Sybil Solutions](https://github.com/sybil-solutions/local-ai-registry)** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `>= 15 tok/s`) so anyone can verify recipes by cloning only this repository. If you also wish to submit recipes upstream to `sybil-solutions/local-ai-registry`, run their official `lab/lab.py` against the same launched server.
