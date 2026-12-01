# Swift-1.5-Qwen3.8-27B (`oMLX 0.8.4` `oQ4e` + `A8` + `MTP` · 128K)

> **🥇 #1 Global Speed for Swift-1.5 27B (`64.4 tok/s`, beats base Qwen-27B!)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4`)

---

## Plain-English Summary

**Strictly beats base `Qwen3.8-27B` on both speed and intelligence** (`86.5` vs `83.3` Track B v2; `69.9` vs `61.8 tok/s` short decode), and claimed the **#1 global record** (`64.4 tok/s` Lab / `758` pref — `2.11×` faster than `llama.cpp` and `+19%` faster than an AMD RX 9070 XT!).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`64.4–69.9 tok/s`, ~50 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB; 🟢 Plenty on 36 GB–64 GB+ |
| **Download Size** | `~16.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Set `a8_prefill_enabled: false` on **M1–M4** Macs (still hits `61.5 tok/s` lossless A16 on M5 Max!). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download scottlowry/Swift-1.5-Qwen3.8-27b-oQ4e-mtp \
  --revision 46ddb0d8108b66c0777385dde86f3383dfacf2e1 \
  --local-dir ~/models/Swift-1.5-Qwen3.8-27b-oQ4e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Swift-1.5-Qwen3.8-27b-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`64.4 tok/s`** |
| **Prefill Speed** | **`758 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`86.5`** (`20/24`) — TB=3072: 62.5% Coding, 83.3% Math, 100% Tools, 100% 64K-110K LC, 0 truncs. Lossless A16 option: 61.5 dec / 600 pref (6/6). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `a8_prefill_enabled: true` (on M5) + `mtp_adaptive_max_depth: 6`: doubles speed over `llama.cpp` (`30.5 → 64.4 tok/s`).
- `thinking_budget_tokens: 3072`: `0` truncations with `28.5 s` median task time.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `scottlowry/Swift-1.5-Qwen3.8-27b-oQ4e-mtp` | `46ddb0d8108b66c0777385dde86f3383dfacf2e1` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
