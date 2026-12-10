# Nemotron-3.5-Bolt-74B-A9B (`24GB` Quant + `RB=3072` · 256K)

> **🧩 74B Hybrid Architecture at Full 256K (`90.3` 3-Seed Track B · `55.5 tok/s` med · `6/6` Clean Soak · `0.0 MiB` Swap-Out)**  
> **Minimum Mac Memory:** `48GB-64GB` · **Verification:** Measured on 128 GB M5 Max · Fits 48–64 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

First Apple Silicon recipe for NVIDIA's 74B hybrid Bolt model at full `256K` context (`21 GiB` download). On **`llama.cpp b12843` Metal**, it jumped **+2.85× in decode and +3.57× in prefill** over `b12600`, qualifying `6/6 ×2` cleanly at **`55.5 tok/s` median (`55.1–55.8`, `n=2`) / `675 tok/s` (`664–685`) prefill** with `0.0 MiB` swap-out on M5 Max.

Adding `--reasoning-budget 3072` (baked into `launch.sh`) lifted intelligence from `80.2` (`18/24`, `6` truncations uncapped) to **`90.3` (`63/72`, `1` truncation) across a full 3-seed 72-task Track B v2 run** (`55.85` short / `44.73` LC tok/s, `0.0 MiB` swap-out), and a clean `b12843` 15-minute soak passed **`6/6` (`100%`) valid visible turns** with `0` errors and `0.0 MiB` swap-out.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`55.1–55.8 tok/s`, ~42 words/sec on M5 Max with `llama.cpp b12843`) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 48 GB; 🟢 Plenty on 64 GB+ |
| **Download Size** | `~21.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5** — be sure to install **`llama.cpp b12843+`** (older `b12600` ran at `19.6 tok/s`). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (`b12843`)** | **`6/6 ×2` + compliance** — Pass 1: `55.1 / 664` · Pass 2: `55.8 / 685` (median **`55.5 / 675`**) · compliance `54.9 / 647` · `0.0 MiB` swap-out |
| **15-Min Endurance Soak (`b12843`, `2026-12-07`)** | **PASSED (`6/6` valid visible turns = `100%`, `5` pairs, `0` request errors, `0` quality failures, `0.0 MiB` swap-out)** *(supersedes earlier `b12600` `4/6` soak logged in [CORRECTIONS.md](../../../CORRECTIONS.md))* |
| **3-Seed Track B v2 (`72` tasks, `RB=3072`)** | **`90.3`** (**`63/72`**, `1` truncation @ **`55.85`** short / **`44.73`** LC tok/s, `0.0 MiB` swap-out) *(uncapped single-seed was `80.2`, `18/24`, `6` truncations)* |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** across qualification, compliance, soak, and 3-seed Track B |

---

## Technical Details & Why These Settings Work

- `-b 4096 -ub 2048 --poll 0`: stable 256K hybrid state residency with zero swap.
- `--reasoning-budget 3072` (default in `launch.sh`; override with `REASONING_BUDGET=0` for uncapped): clears `90+` 3-seed AST intelligence by preventing mid-answer reasoning cutoffs.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF` | `e0fecb69cb3e5e4c5e8a056fa2aec98c78e91246` | `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
