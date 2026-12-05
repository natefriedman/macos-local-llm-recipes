# LFM3-VL-2B (`QAD-Q4_0` · 125K Text Mode for 8 GB Macs)

> **🪶 Tiny `2.05 GiB` 125K Multimodal-Base Helper (`69.3 tok/s`)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air (`local-ai-registry #637`) · **Setup:** 🟢 Easy (3 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

A sub-1 GiB (`0.98 GiB`) download that runs at **`69.3 tok/s`** with **`125K` context** in **`2.05 GiB` RSS** — leaving ~6 GB free for macOS and Chrome. Verified `6/6 ×2` in text mode (`--no-mmproj`) on an 8 GB M2 MacBook Air (`0.0–39.1 MiB` `vm_stat` swap-out) with `100%` Tools and `87.5%` Math (`53.1` overall Track B). **Important soak caveat (`2026-12-05`):** during the 15-minute fanless soak (`51` turns, `0` HTTP/stream errors, `64.9 tok/s`), **`0 of 51` turns produced visible `content`** because uncapped reasoning filled the soak turn's `max_tokens` cap before answering; `launch.sh` now defaults `--reasoning-budget 2048`.

*(For higher coding/long-context accuracy on 8 GB Macs, pick **[`LFM3-1.7B`](../lfm3-1.7b/README.md)** at `87.5` Track B. For full Vision + `2×125K` on 16 GB+ Macs, see **[`recipes/16gb/lfm3-vl-2b/`](../../16gb/lfm3-vl-2b/README.md)**.)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`69.3 tok/s` peak / `64.9 tok/s` sustained fanless on M2 Air 8 GB) |
| **Context Memory** | 125K (~300 pages) |
| **Multitasking Headroom** | 🟢 Plenty of room (`2.05 GiB` RSS — Chrome, Slack & VS Code stay snappy) |
| **Download Size** | `~0.98 GiB` |
| **Vision (Images)** | ❌ Text / Tools mode verified on 8 GB (`--no-mmproj`) |
| **Chip Compatibility** | Runs effortlessly on **every M1–M5 Mac**. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM3-VL-2B-GGUF \
  LFM3-VL-2B-QAD-Q4_0.gguf \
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

- **Measured Hardware:** Apple M2 MacBook Air 8 GB (fanless, 10-core GPU, `91.0 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`69.3 / 388` pass 1 · `69.2 / 430` pass 2 · `0.0–39.1 MiB` swap-out · merged in [`local-ai-registry #637`](https://github.com/sybil-solutions/local-ai-registry/pull/637)) |
| **15-Min Fanless Soak** | **FAILED visible-answer gate (`0/51` visible replies)** — `64.9 tok/s`, `51` turns with `0` HTTP errors, `1.95 GiB` RSS (reasoning exhausted turn `max_tokens` when run uncapped; see [CORRECTIONS.md](../../../CORRECTIONS.md)) |
| **Intelligence (Track B, 28 tasks, `RB=2048`)** | **`53.1`** (`16/28`) — `100%` Tools, `87.5%` Math, `0%` Coding, `25%` LC (`3` truncations) |
| **Peak RSS / Swap-Out (`vm_stat`)** | **`2.05 GiB` RSS** (`1.95 GiB` during soak) · **`0.0–39.1 MiB` swap-out** |

---

## Technical Details & Why These Settings Work

- `-c 128000 -ctk q8_0 -ctv q8_0 --no-mmproj`: keeps the text-only backbone at `2.05 GiB` RSS with full `125K` `q8_0` KV inside an 8 GB Mac's default budget.
- `--temp 0.1 --top-k 50 --repeat-penalty 1.1`: Liquid AI's recommended deterministic-leaning sampling.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM3-VL-2B-GGUF` | `1add221a5ea6c047fcf1eaaf2d247939d7cf8849` | `LFM3-VL-2B-QAD-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 32768
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
