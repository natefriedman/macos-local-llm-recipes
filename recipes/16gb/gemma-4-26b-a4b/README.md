# Gemma 4 26B-A4B (`UD-IQ3_S` & `UD-IQ2_M` · `2×64K`)

> **🧠 #2 Overall Intelligence on 16 GB (`96.9` Track B)**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Proof that **26B MoE crushes 12B dense** on a 16 GB Mac: `Gemma 4 26B` ran **+58.9% faster** (`28.6` vs `18.0 tok/s`) and scored **+25 points higher** (`96.9` vs `71.9`) than `Gemma 4 12B` on the exact same laptop! Pick **`UD-IQ3_S`** (default in `launch.sh`) for **`96.9` (`27/28`)** accuracy (`100%` Coding, Tools, and 32K Recall at `24.5 tok/s`), or **`UD-IQ2_M`** (`VARIANT=iq2m`) for `100%` GPU speed at `28.6 tok/s` (`90.6` Track B).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Steady reading pace (`24.5–28.6 tok/s`, ~18–21 words/sec on M1 Pro) |
| **Context Memory** | 2 × 64K (~150 pages × 2 slots) |
| **Multitasking Headroom** | 🟠 Tight fit (`10.1–11.1 GiB` — close heavy browser tabs before running for smoothest performance) |
| **Download Size** | `~10.6 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5**. **Critical rule:** NEVER set `temperature=0` on Gemma 4 — greedy decoding caused 10/10 reasoning loops (`68.8`). Always keep `--temp 1.0 --top-p 0.95 --top-k 64` (already baked in!). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download unsloth/gemma-4-26B-A4B-it-GGUF \
  gemma-4-26B-A4B-it-UD-IQ3_S.gguf \
  --revision c099eb48e663fd284577b04978a94ffccb261841 \
  --local-dir ~/models/gemma-4-26b-iq3s
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari or Chrome to chat immediately — no extra apps needed! (Or connect Cursor / Claude Code / Open WebUI to `http://127.0.0.1:8080/v1`.)

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, 168.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`25.5 tok/s`** (`--n-cpu-moe 6`; `28.6 tok/s` on `UD-IQ2_M`) |
| **Prefill Speed** | **`80 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`96.9`** (`27/28`) — UD-IQ3_S (`--n-cpu-moe 6`): 100% Coding, 100% Tools, 100% 16K–32K Recall. UD-IQ2_M (100% GPU): 28.6 dec / 86 pref, `93.8` Track B (`26/28`). |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **100% GPU Faster Variant (`UD-IQ2_M`, `9.2 GiB`):** Download `gemma-4-26B-A4B-it-UD-IQ2_M.gguf` from the exact same HF repo/commit (`c099eb48e663fd284577b04978a94ffccb261841`) and omit `--n-cpu-moe 2` → **`28.6 tok/s`** dec / `86` pref, `10.13 GiB` RSS, **`90.6` (`25/28`)** Track B.
- **Have 32 GB+ RAM?** See [`recipes/32gb-36gb/gemma-4-26b-a4b-qat4/`](../../32gb-36gb/gemma-4-26b-a4b-qat4/README.md) for 4-bit QAT + Vision on `oMLX 0.8.4` (`83.2 tok/s`).

---

## Technical Details & Why These Settings Work

- `--n-cpu-moe 6` + `-b 256 -ub 128`: lifts decode `24.5 → 25.5 tok/s` while lowering peak wired memory (`12.36 GiB` peak wired, `11.08 GiB` RSS) vs `--n-cpu-moe 2` (do not raise `-ub` to `256` on 16 GB — we verified `ub256` OOMs!).
- `--temp 1.0 --top-p 0.95 --top-k 64`: Google's official sampling eliminates greedy loop failures (`+21.8 pts` jump).
- `--chat-template-kwargs '{"enable_thinking":true}'`: ensures separate reasoning works across every client.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `unsloth/gemma-4-26B-A4B-it-GGUF` | `c099eb48e663fd284577b04978a94ffccb261841` | `gemma-4-26B-A4B-it-UD-IQ3_S.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
