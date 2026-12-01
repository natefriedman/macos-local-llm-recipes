# Qwen3.8-27B-Pi (`Q4_K_M` + `RB=2048` · 256K)

> **🧠 Deep Math & Logic 27B (`90.6` Track B v2 · `100%` Math/Tools/LC)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Slower because it is a 27B dense model without MTP (`28.2 tok/s`, comfortable reading pace), but **razor-sharp on math, tools, and 110K long-context synthesis**: scored **`90.6` (`21/24`, `100%` Math, `100%` Tools, `100%` LC, `0` truncs)** once capped with `--reasoning-budget 2048` (our Sweep C A/B proved `RB=2048` lifted it `+16.7 pts` and doubled speed!).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Comfortable reading pace (`28.2 tok/s`, ~21 words/sec on M5 Max) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB (use `q8_0` KV if tight); 🟢 Plenty on 36 GB+ |
| **Download Size** | `~15.4 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs identically on **M1–M5** Macs. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download bytkim/Qwen3.8-27B-pi-GGUF \
  Qwen3.8-27B-pi-Q4_K_M.gguf \
  --revision 97caacb971d9246520fa8db5282a06bd36b103df \
  --local-dir ~/models/qwen3.8-27b-pi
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
| **Decode Speed** | **`28.2 tok/s`** |
| **Prefill Speed** | **`265 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`90.6`** (`21/24`) — RB=2048: 62.5% Coding, 100% Math, 100% Tools, 100% 64K-110K LC, 0 truncs. |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--reasoning-budget 2048`: turns slow, over-thinking 13K-token loops into `2.0×` faster, `0`-timeout answers.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `bytkim/Qwen3.8-27B-pi-GGUF` | `97caacb971d9246520fa8db5282a06bd36b103df` | `Qwen3.8-27B-pi-Q4_K_M.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
