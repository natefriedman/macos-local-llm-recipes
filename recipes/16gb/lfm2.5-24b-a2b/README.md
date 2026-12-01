# LFM2.5-24B-A2B (`QAD-Q2_K_L` · 128K)

> **⚡ #2 Ultra-Fast Smart Agent on 16 GB**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

The **snappiest smart assistant on a 16 GB Mac**. Thanks to Liquid AI's Quantization-Aware Distillation (`QAD-Q2_K_L`), this 2-bit MoE actually beat 3-bit PTQ on every axis — streaming at **`62.1 tok/s`** (~46 words/sec, faster than cloud ChatGPT!) and reading long prompts at `292–315 tok/s`, while scoring **`90.6` (`25/28`)** with `100%` on Tools, Math, and 32K Recall.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`62.1 tok/s`, ~46 words/sec on M1 Pro; ~35–42 tok/s on M2–M4 Air) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡–🟠 Moderate to tight (`4.75 GiB` with `q4_0` KV; `10.41 GiB` with `q8_0` KV — close heavy browser tabs if using `q8_0` KV) |
| **Download Size** | `~8.9 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs great across **M1–M5** Macs (only 2B active parameters per token make it unusually fast even on base M1/M2 Air!). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600 / b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM2.5-24B-A2B-GGUF \
  LFM2.5-24B-A2B-QAD-Q2_K_L.gguf \
  --revision d790f111166905bfb36a81e12a403701ac23a1ca \
  --local-dir ~/models/lfm2.5-24b-qad-q2kl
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
| **Decode Speed** | **`62.1 tok/s`** |
| **Prefill Speed** | **`292 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`90.6`** (`25/28`) — 100% Tools, 100% Math, 100% 16K–32K Recall; beat 3-bit UD-Q3_K_XL (87.5, 54.7 tok/s) on every dimension. |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **Max-Prefill / Lower-RAM variant (`b12843`, `-ctk q4_0 -ctv q4_0 -b 2048 -ub 1024`):** `60.8 tok/s` dec / **`315 tok/s`** pref, `9.83 GiB` RSS (or `4.75 GiB` at `-ub 512`).
- **Have 32 GB+ RAM?** See [`recipes/32gb-36gb/lfm2.5-24b-a2b-6bit/`](../../32gb-36gb/lfm2.5-24b-a2b-6bit/README.md) (`161.1 tok/s` dec / `5,265` true prefill on M5 Max).

---

## Technical Details & Why These Settings Work

- `QAD-Q2_K_L` beats `UD-Q3_K_XL` PTQ by `+3.1` Track B pts, `+13%` decode, `+29%` prefill, and `-34%` RAM.
- `-ctk q8_0 -ctv q8_0 -b 1024 -ub 512`: surprisingly ran slightly *faster* (`62.1` vs `61.8 tok/s`) with higher KV precision than `q4_0` KV!
- Need maximum prefill (`315 tok/s`) or lower RSS (`4.75–9.8 GiB`)? Switch to `-ctk q4_0 -ctv q4_0 -b 2048 -ub 1024` on `b12843` (`60.8 tok/s` dec / `315` pref).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM2.5-24B-A2B-GGUF` | `d790f111166905bfb36a81e12a403701ac23a1ca` | `LFM2.5-24B-A2B-QAD-Q2_K_L.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
