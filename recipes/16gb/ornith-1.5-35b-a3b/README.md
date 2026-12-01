# Ornith-1.5-35B-A3B (`IQ2_XXS` + `RB=2048` · 128K)

> **🔥 First 35B MoE 100% GPU-Resident on 16 GB**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · `llama.cpp b12843`)

---

## Plain-English Summary

Previously thought impossible inside a 16 GB Mac's default 10.67 GiB GPU limit: a full **35-billion-parameter MoE** running **100% on the Metal GPU** at `128K` context in just `6.87 GiB` RSS! Streams at **`41.2 tok/s`** (~31 words/sec) and hits **`84.4` (`23/28`, `0` truncations)** with `--reasoning-budget 2048` — matching `Ornith-1.5-9B` intelligence while running `+24%` faster decode and `+146%` faster prefill.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`41.2 tok/s`, ~31 words/sec on M1 Pro; ~22–28 tok/s on M2–M4 Air) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡 Moderate headroom (`6.87 GiB` RSS — comfortable alongside browser & editor) |
| **Download Size** | `~9.6 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Works across **M1–M5** Macs. For 32 GB+ Macs, step up to the full `Q4_K_M` recipe in [`32gb-36gb/ornith-1.5-35b-a3b-q4km/`](../../32gb-36gb/ornith-1.5-35b-a3b-q4km/README.md). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download bartowski/Ornith-1.5-35B-A3B-GGUF \
  Ornith-1.5-35B-A3B-IQ2_XXS.gguf \
  --revision 64b0493d34a5ca4c1b4ad67bb99b41d74b4f07d6 \
  --local-dir ~/models/ornith-1.5-35b-iq2xxs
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
| **Decode Speed** | **`41.2 tok/s`** |
| **Prefill Speed** | **`138 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`84.4`** (`23/28`) — With --reasoning-budget 2048: 100% Tools, 100% 16K–32K, 87.5% Math, 50% Coding, 0 truncations (up from 81.2 uncapped). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `-b 512 -ub 128 -ctk q4_0 -ctv q4_0`: keeps `9.56 GiB` model + 128K KV + scratch strictly under `10.67 GiB` Metal limit.
- `--reasoning-budget 2048`: cuts average tokens/task `-42.1%` (`1,898 → 1,098`) and wall time `-30.9%` while lifting Coding `37.5% → 50.0%`.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `bartowski/Ornith-1.5-35B-A3B-GGUF` | `64b0493d34a5ca4c1b4ad67bb99b41d74b4f07d6` | `Ornith-1.5-35B-A3B-IQ2_XXS.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
