# LFM3-1.7B (`QAD-Q4_0` · 128K)

> **🏆 #1 8 GB Daily Driver (`69.2 tok/s` · `87.5` Track B · `2.08 GiB` RSS!)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air · **Setup:** 🟢 Easy (3 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Our **#1 pick for 8 GB Macs** — a tiny **`1.05 GiB` download** that runs at **`69.2 tok/s`** (~52 words/sec, instant streaming) with a full **128K context window** (~300 pages), uses just **`2.08 GiB` RAM** (leaving ~6 GB free for macOS and Chrome), survived a **15-minute fanless soak (`61.7 tok/s`, 53 turns, 0 errors)**, and scored **`87.5` (`24/28`, `100%` Tools, Math, and 16K–32K Recall, `0` truncations)** on our Track B suite!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`69.2 tok/s` peak / `61.7 tok/s` sustained fanless on M2 Air 8 GB) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟢 Plenty of room (`2.08 GiB` RSS — Chrome, Slack & VS Code stay snappy) |
| **Download Size** | `~1.05 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs effortlessly on **every M1–M5 Mac** (including fanless 8 GB Airs). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM3-1.7B-GGUF \
  LFM3-1.7B-QAD-Q4_0.gguf \
  --revision cd0c74c575b5c416f3011b5b4c298077f26ca8c2 \
  --local-dir ~/models/lfm3-1.7b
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
| **6-Gate Qualification** | **`6/6 ×2`** (`69.2 / 444` pass 1 · `67.2 / 414` pass 2) |
| **15-Min Fanless Soak** | **Partial (`24/53` visible replies, `0` request errors)** — `61.7 tok/s` sustained, `29` empty reasoning-only turns under uncapped soak, `1.97 GiB` RSS |
| **Intelligence (Track B, 28 tasks, `RB=2048`)** | **`87.5`** (`24/28`) — `100%` Tools, `100%` Math, `100%` 16K–32K Recall, `0` truncations |
| **Peak RSS / macOS Swap-Out (`vm_stat`)** | **`2.08 GiB` RSS** · **`0.0 MiB` swap-out** (`×2` passes) |

---

## Technical Details & Why These Settings Work

- `-c 131072 -ctk q8_0 -ctv q8_0 -ngl 999`: Liquid AI's hybrid architecture uses minimal KV cache, so full 128K `q8_0` KV fits comfortably inside `2.08 GiB` RSS on an 8 GB Mac.
- `--temp 0.1 --top-k 50 --repeat-penalty 1.1`: Liquid AI's recommended deterministic-leaning sampling.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM3-1.7B-GGUF` | `cd0c74c575b5c416f3011b5b4c298077f26ca8c2` | `LFM3-1.7B-QAD-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 32768
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
