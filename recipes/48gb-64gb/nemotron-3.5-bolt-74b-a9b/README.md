# Nemotron-3.5-Bolt-74B-A9B (`24GB` Quant · 256K)

> **🧩 74B Hybrid Architecture at Full 256K**  
> **Minimum Mac Memory:** `48GB-64GB` · **Verification:** Measured on 128 GB M5 Max · Fits 48–64 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

First Apple Silicon recipe for NVIDIA's 74B hybrid Bolt model at full `256K` context (`21 GiB` download). Qualified `6/6 ×2` cleanly at **`19.6 tok/s`** (~15 words/sec, steady reading pace) on M5 Max.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Steady reading pace (`19.6 tok/s`, ~15 words/sec on M5 Max) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 48 GB; 🟢 Plenty on 64 GB+ |
| **Download Size** | `~21.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5** (best on Max/Ultra chips with ≥ 400 GB/s bandwidth to stay above 15 tok/s). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF \
  NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf \
  --revision e0fecb69cb3e5e4c5e8a056fa2aec98c78e91246 \
  --local-dir ~/models/nemotron-3.5-bolt-74b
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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`19.6 tok/s`** |
| **Prefill Speed** | **`197 tok/s`** |
| **Intelligence** | Passed 6/6 twice identically (19.6 / 19.6 tok/s, 192 / 197 pref). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `-b 4096 -ub 2048 --poll 0`: stable 256K hybrid state residency with zero swap.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF` | `e0fecb69cb3e5e4c5e8a056fa2aec98c78e91246` | `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
