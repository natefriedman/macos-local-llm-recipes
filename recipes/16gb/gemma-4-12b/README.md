# Gemma 4 12B (`QAT Q4_0` + `Q4 MTP2` · `2×64K`)

> **✨ Dense 12B Speculative Decoding Showcase (+15.6% MTP Boost)**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Official Google Quantization-Aware Trained (`QAT`) 12B dense Gemma 4 accelerated with a `Q4_0` MTP draft head (`18.0 → 20.8 tok/s`, **+15.6% speedup** because dense models reuse the exact same weights during verification!). Note: For maximum speed and intelligence on 16 GB, [`Gemma 4 26B-A4B`](../gemma-4-26b-a4b/README.md) (`24.5–28.6 tok/s`, `96.9` Track B) beats 12B dense — pick 12B only if you specifically want Google's official 4-bit QAT dense checkpoint with extra RAM headroom.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Steady reading pace (`20.8 tok/s`, ~15 words/sec on M1 Pro) |
| **Context Memory** | 2 × 64K (~150 pages × 2 slots) |
| **Multitasking Headroom** | 🟡 Moderate headroom (`7.75 GiB` — Chrome & VS Code fit comfortably) |
| **Download Size** | `~7.6 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5**. Keep `--temp 1.0 --top-p 0.95 --top-k 64` (never `temperature=0`). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download google/gemma-4-12B-it-qat-q4_0-gguf \
  gemma-4-12b-it-qat-q4_0.gguf \
  --revision 29d097773436b69ff9feafd636ab4cf873786537 \
  --local-dir ~/models/gemma-4-12b-qat

hf download ggml-org/gemma-4-12B-it-GGUF \
  mtp-gemma-4-12B-it-Q4_0.gguf \
  --revision 501d13dba70e3c02b1b12c78fd9e6b08ad413960 \
  --local-dir ~/models/gemma-4-12b-qat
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
| **Decode Speed** | **`20.8 tok/s`** |
| **Prefill Speed** | **`41 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`71.9`** (`22/28`) — +15.6% decode vs non-MTP baseline (18.0 tok/s, 50 pref, 5.57 GiB RSS). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--spec-type draft-mtp --spec-draft-n-max 2`: wins cleanly on *dense* 12B models (whereas MTP hurts MoEs on M1 Pro!).
- `-b 256 -ub 128`: stays strictly inside M1 Pro's `10.67 GiB` Metal limit across 2×64K slots.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `google/gemma-4-12B-it-qat-q4_0-gguf` | `29d097773436b69ff9feafd636ab4cf873786537` | `gemma-4-12b-it-qat-q4_0.gguf` |
| `ggml-org/gemma-4-12B-it-GGUF` | `501d13dba70e3c02b1b12c78fd9e6b08ad413960` | `mtp-gemma-4-12B-it-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
