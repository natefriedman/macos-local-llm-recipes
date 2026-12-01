# LFM3-VL-2B (`QAD-Q4_0` + Vision · `2×125K`)

> **📷 #3 Instant Speed, Tiny RAM & Vision Anchor**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (3 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

The ultimate **lightweight, always-on Mac helper with built-in image understanding**. Downloads in under a minute (`1.9 GiB`), uses just `3.1 GiB` of RAM, supports dragging screenshots/images directly into `http://127.0.0.1:8080`, streams at **`110.2 tok/s`** (~82 words/sec), and nailed `100%` on our tool-calling tests. Not intended for hard multi-file Python coding (`50.0` Track B), but unbeatable for quick vision, triage, summaries, and battery use.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`110.2 tok/s`, ~82 words/sec on M1 Pro; ~50–85 tok/s on M1–M4 Air) |
| **Context Memory** | 2 × 125K (~300 pages per slot) |
| **Multitasking Headroom** | 🟢 Plenty of room (`3.1 GiB` total — leave every app, browser tab, and Docker container open!) |
| **Download Size** | `~1.9 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | Runs effortlessly on **every Apple Silicon Mac** (even 8 GB Macs can run a 1-slot `-c 65536 -np 1` variant!). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM3-VL-2B-GGUF \
  LFM3-VL-2B-QAD-Q4_0.gguf \
  mmproj-LFM3-VL-2B-Q8_0.gguf \
  --revision 1add221a5ea6c047fcf1eaaf2d247939d7cf8849 \
  --local-dir ~/models/lfm3-vl-2b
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
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`110.2 tok/s`** |
| **Prefill Speed** | **`592 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`50.0`** (`15/28`) — 100% Tools, 75% Math, Vision enabled; small 2B model is not for hard coding (0% Coding). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--mmproj mmproj-LFM3-VL-2B-Q8_0.gguf`: activates native image/screenshot understanding.
- `-c 256000 -np 2` (`2×125K`) with `q8_0` KV fits in just `3.13 GiB` total RSS.
- `--temp 0.1 --top-k 50 --repeat-penalty 1.1`: Liquid AI's recommended crisp sampling for LFM3-VL.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM3-VL-2B-GGUF` | `1add221a5ea6c047fcf1eaaf2d247939d7cf8849` | `LFM3-VL-2B-QAD-Q4_0.gguf`, `mmproj-LFM3-VL-2B-Q8_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
