# Qwen3.5-9B (`oMLX 0.8.4` 4-bit + `TB=2048` · 128K)

> **🪶 Low-RAM Qwen Champion (+65% faster than `llama.cpp`)**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟡 Moderate (5 min · `oMLX 0.8.4` — or Easy `llama.cpp` option)

---

## Plain-English Summary

The poster child for **both** native MLX acceleration and thinking budgets on 16 GB Macs: moving `Qwen3.5-9B` from `llama.cpp` (`20.6 tok/s`) to `oMLX` jumped decode speed **+64.6% to `33.9 tok/s`**, and capping `<think>` at `2,048` tokens vaulted its Track B score by **`+28.1 points` (`59.4 → 87.5`, `24/28`)** while cutting wall-clock time `-32%` — all inside just **`5.35 GiB`** of RAM!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`33.9 tok/s`, ~25 words/sec on M1 Pro; ~20–25 tok/s on M2–M4 Air) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟢 Plenty of room (`5.35 GiB` — leaves ~10.6 GiB free for macOS, Chrome & VS Code!) |
| **Download Size** | `~5.2 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs across **M1–M5** Macs. Keep `a8_prefill_enabled: false` on M1–M4 (set `true` on M5 for faster prefill). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4 (also verified on 0.8.0)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download mlx-community/Qwen3.5-9B-MLX-4bit \
  --revision 938d8919941c6e7efd3c7150eff7fe9d12afa631 \
  --local-dir ~/models/Qwen3.5-9B-MLX-4bit
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen3.5-9B-MLX-4bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, 168.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`33.9 tok/s`** |
| **Prefill Speed** | **`111 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`87.5`** (`24/28`) — TB=2048 lifted score from 59.4 -> 87.5 (+28.1 pts), Coding 25% -> 62.5%, 16K-32K 50% -> 100%, wall time -32%! |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **Easiest `llama.cpp` GGUF Alternative (no Python venv):** Download `unsloth/Qwen3.5-9B-GGUF@3885219b6810b007914f3a7950a8d1b469d598a5` (`Qwen3.5-9B-Q4_K_M.gguf`) and run with `-c 131072 -ctk q8_0 -ctv q8_0 -fa on --reasoning-format deepseek --reasoning-budget 2048` → `20.6 tok/s` dec / `115` pref, `7.47 GiB` RSS (6/6 qualified).

---

## Technical Details & Why These Settings Work

- `thinking_budget_enabled: true, thinking_budget_tokens: 2048`: single biggest win (`59.4 → 87.5`, `-41.3%` tokens/task, `-32%` runtime).
- `model_type_override: "llm"`: loads text-only without vision overhead, keeping peak RSS at just `5.35 GiB` at full `128K`.
- `turboquant_kv_enabled: true` (4-bit) + `--memory-guard off`: fits 128K cleanly inside 16 GB without throttling.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Qwen3.5-9B-MLX-4bit` | `938d8919941c6e7efd3c7150eff7fe9d12afa631` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
