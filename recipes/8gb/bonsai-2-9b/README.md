# Ternary-Bonsai-2-9B (`Q2_0` · 64K for 8 GB Macs)

> **🧠 Full 9B Reasoning Model in 3.3 GiB on Fanless 8 GB Air (`78.1` Track B)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air · **Setup:** 🟢 Easy (3 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

A full **9-billion-parameter Qwen3.5-based reasoning model** qualified `6/6 ×2` and **15-minute soaked** on a fanless **8 GB M2 MacBook Air** (`3.19–3.34 GiB` RSS, zero `sudo` tweaks)! Using `64K` context with `q4_0` KV cache and `-ub 128` keeps peak Metal allocation cleanly below macOS's `~5.33 GiB` wired cap while hitting **`17.2 tok/s`** (~13 words/sec, steady reading pace) and **`78.1` (`22/28`, `100%` Tools & Math, `0` truncations)** on Track B.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Steady reading pace (`17.2 tok/s` peak / `15.9 tok/s` sustained fanless on M2 Air 8 GB) |
| **Context Memory** | 64K (~150 pages) |
| **Multitasking Headroom** | 🟡 Moderate (`3.19–3.34 GiB` RSS — light Chrome tabs fit cleanly) |
| **Download Size** | `~2.56 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **every 8 GB+ M1–M5 Mac**. On 16 GB+ Macs, use [`recipes/16gb/bonsai-2-9b/`](../../16gb/bonsai-2-9b/README.md) for 256K `q8_0` KV (`26.9 tok/s` on M1 Pro). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download prism-ml/Ternary-Bonsai-2-9B-gguf \
  Ternary-Bonsai-2-9B-Q2_0.gguf \
  --revision 5b2abb02362efbed46bbe204014b02837778b2c2 \
  --local-dir ~/models/bonsai-2-9b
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

- **Measured Hardware:** Apple M2 MacBook Air 8 GB (fanless, 10-core GPU, `91.0 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`17.2 / 102` pass 1 · `16.8 / 102` pass 2) |
| **15-Min Fanless Soak** | **Partial (`5/12` visible replies, `0` request errors)** — `15.9 tok/s` sustained, `7` empty reasoning-only turns under uncapped soak, `3.28 GiB` RSS |
| **Intelligence (Track B, 28 tasks, `RB=2048`)** | **`78.1`** (`22/28`) — `100%` Tools, `100%` Math, `0` truncations |
| **Peak RSS / macOS Swap-Out (`vm_stat`)** | **`3.19–3.34 GiB` RSS** · **`0.0 MiB` swap-out** (`×2` passes) |

---

## Technical Details & Why These Settings Work

- `-c 65536 -ctk q4_0 -ctv q4_0 -b 512 -ub 128`: trims KV + scratch buffers so a 9B reasoning model stays safely under the 8 GB Mac's `~5.33 GiB` default Metal GPU wired cap.
- `--presence-penalty 1.0 --repeat-last-n 64`: Prism ML's recommended anti-repetition sampling for Bonsai-2.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `prism-ml/Ternary-Bonsai-2-9B-gguf` | `5b2abb02362efbed46bbe204014b02837778b2c2` | `Ternary-Bonsai-2-9B-Q2_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 32768
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
