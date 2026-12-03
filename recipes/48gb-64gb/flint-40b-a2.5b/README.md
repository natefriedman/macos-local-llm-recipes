# Flint-40B-A2.5B (`Q4_K_M` & `Q8_0` · `2×64K`)

> **🥇 #1 Global Record & Interactive 2-Client King (`2.90 s` Contended TTFT!)**  
> **Minimum Mac Memory:** `48GB-64GB` · **Verification:** Measured on 128 GB M5 Max · `Q4_K_M` fits 48 GB+, `Q8_0` fits 64 GB+ · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

The **undisputed interactive 2-client champion**! If two editors, agents, or teammates hit your Mac at the same time — even while one client is ingesting a massive 56K-token prompt — tuning micro-batch size to `-b 2048 -ub 2048` slashes the second client's wait time **`10.5×` (`30.56 s → 2.90 s`)** with 100% recall while still decoding at **`106.7 tok/s`** (or **`108.5 tok/s`** with `-b 4096 -ub 2048`, #1 globally!). Have 64 GB+? Step up to near-lossless **`Q8_0`** at `98.4 tok/s`!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`106.7–108.5 tok/s` Q4, `98.4 tok/s` Q8 on M5 Max) |
| **Context Memory** | 2 × 64K (~150 pages × 2 concurrent clients) |
| **Multitasking Headroom** | 🟡 Moderate on 48 GB (`Q4_K_M`); 🟢 Plenty on 64 GB+ (`Q4_K_M` or `Q8_0`!) |
| **Download Size** | `~25.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs identically on **M1–M5** Macs. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600 / b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download ggml-org/Flint-GGUF \
  Flint-Q4_K_M.gguf \
  --revision b6763353f6f47bb4ae94f9f57d2d36906d2e4543 \
  --local-dir ~/models/flint-40b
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
| **Decode Speed** | **`115.2 tok/s`** (`llama.cpp b12843` `6/6 ×2`: `114.1 / 115.2`; `b12600`: `106.7`) |
| **Prefill Speed** | **`2,044 tok/s`** (`b12843`: `1,883 / 2,044`) |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`81.2`** (`20/24`) — RB=3072: 75.0% Coding, 100% Math, 100% Tools, 50% 64K-110K LC, 0 truncs, 17.4s median task wall. |
| **2-Client Contended TTFT (during 56K prefill)** | **`2.9 s`** (`10.5×` faster than default batching) |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **Peak-Decode 2-Client-Safe (`-b 4096 -ub 2048`):** **`108.5 tok/s`** decode / `1,952` pref, `5.38 s` contended 2-client TTFT (#1 global decode!).
- **64 GB+ Near-Lossless Quality Tier (`Flint-Q8_0.gguf`, ~42 GiB, same repo/commit `b6763353`):** **`98.4 tok/s`** decode / `1,961` pref (`6/6 ×2`).

---

## Technical Details & Why These Settings Work

- `-b 2048 -ub 2048`: cuts 2-client head-of-line blocking during 56K prefill **`10.5×`** (`30.56 s → 2.90 s`) at only `-1.8%` aggregate prefill cost!
- Even beats `oMLX 0.8.0` (`18.81 s`) by `6.5×` on interactive 2-client responsiveness with 100% needle recall.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `ggml-org/Flint-GGUF` | `b6763353f6f47bb4ae94f9f57d2d36906d2e4543` | `Flint-Q4_K_M.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
