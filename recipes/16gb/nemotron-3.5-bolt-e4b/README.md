# Nemotron-3.5-Bolt-E4B (`Q4_0` · `2×64K`)

> **🎯 Compact High-Accuracy Coding & Math Workhorse**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Small download (`5.0 GiB`), zero KV compression (`f16` KV), snappy typing (**`44.4 tok/s`**, ~33 words/sec), and a standout **`90.6` (`26/28`)** Track B score (`100%` Math, `100%` Tools, `87.5%` Coding, `0` truncations, ultra-concise `928` avg tok/task!). A great pick if you have tight SSD space or want two simultaneous 64K slots.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`44.4 tok/s`, ~33 words/sec on M1 Pro; ~24–32 tok/s on M2–M4 Air) |
| **Context Memory** | 2 × 64K (~150 pages × 2 slots) |
| **Multitasking Headroom** | 🟡 Moderate headroom (`6.6 GiB` — Chrome & VS Code run comfortably alongside it) |
| **Download Size** | `~5.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs identically on **M1–M5** Macs. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600 / b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download bartowski/NVIDIA-Nemotron-3.5-Bolt-E4B-GGUF \
  NVIDIA-Nemotron-3.5-Bolt-E4B-Q4_0.gguf \
  --revision 7a243bc11b80212594a71d2ecddde5798a43e265 \
  --local-dir ~/models/nemotron-3.5-bolt-e4b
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
| **Decode Speed** | **`44.4 tok/s`** |
| **Prefill Speed** | **`220 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`90.6`** (`26/28`) — 87.5% Coding, 100% Tools, 100% Math, 75% 16K–32K Recall; 0 truncations; 928 avg tok/task. |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **`oMLX 0.8.4` MLX 4-Bit (`1×128K`, Ultra-Light `4.86 GiB` RSS):** Now a dedicated recipe at **[`recipes/16gb/nemotron-3.5-bolt-e4b-omlx/`](../nemotron-3.5-bolt-e4b-omlx/README.md)**! Passed **`6/6 ×3`** at `43.8 / 207`, `43.7 / 196`, and **`46.7 / 222` tok/s** (`0` `vm_stat` swapouts) + 15-minute soak (`37.1 tok/s`, `40` turns, `0` errors) with Track B **`84.4` (`24/28`, `0` truncations, `100%` Tools & Math)**. Great option if you want a full `128K` single slot with maximum browser/IDE headroom.

---

## Technical Details & Why These Settings Work

- `-ctk f16 -ctv f16`: small `5.0 GiB` footprint leaves plenty of room for lossless 16-bit KV across two 64K slots.
- `Q4_0`: avoids older M1/M2 k-quant dequant bottlenecks.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `bartowski/NVIDIA-Nemotron-3.5-Bolt-E4B-GGUF` | `7a243bc11b80212594a71d2ecddde5798a43e265` | `NVIDIA-Nemotron-3.5-Bolt-E4B-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
