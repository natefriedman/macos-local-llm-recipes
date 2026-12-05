# Qwen3.8-Flash-Next (`oMLX 0.8.0` `oQ4e` + `A8` + `F16 KV` + `TB=3072` · 128K / 256K)

> **🏆 #1 Overall 128 GB Daily Driver & Intelligence King (`96.9` / `93.1` 3-Seed)**  
> **Minimum Mac Memory:** `128GB` · **Verification:** Physically measured on 128 GB M5 Max (+ independently reproduced by community on a second M5 Max!) · **Setup:** 🟡 Moderate (5 min · `oMLX 0.8.0`)

---

## Plain-English Summary

The **undisputed #1 daily driver for 128 GB Macs**. Independently verified by the community (~2× faster prefill than Ollama), faster decode than an **NVIDIA RTX 5090 32 GB** (`107.9` vs `87.4 tok/s`), and **5.77× decode / 18.1× prefill** faster than Slotstream! With `TB=3072`, it scored **`96.9 / 100` (`23/24`)** on seed-42 and **`93.1` (`66/72`, `0` truncations)** across 3 seeds on Track B v2 — strictly crushing 2-bit 320B GLM (`83.3`) at 3× the speed. Add **`8 GB` hot prefix cache** (`CACHE_MODE=hot8g`) to slash 116K warm waits **14.2×** (`44.66 s → 3.15 s`), or **`16 GB` persistent SSD cache** (`CACHE_MODE=persistent`) to recover 119K context across restarts **8.1×** faster!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`107.9 tok/s` Lab / `87.6` short / `79.4` LC, ~65–80 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) · 256K option (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 128 GB (close other local AI servers; normal browser/IDE work runs smoothly with `0.0 MiB` swap!) |
| **Download Size** | `~100.4 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | **M5 Max/Ultra:** keep `a8_prefill_enabled: true` (`2,768 tok/s` prefill, zero accuracy loss). **M3/M4 Max 128 GB:** set `a8_prefill_enabled: false` (lossless `A16` still hits `106.6 tok/s` dec / `2,362` pref on M5 Max!). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.0 (pinned)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download Jundot/Qwen3.8-Flash-Next-oQ4e-mtp \
  --revision b1fed839da5132038abb0e09ebf626064b7f8e21 \
  --local-dir ~/models/Qwen3.8-Flash-Next-oQ4e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen3.8-Flash-Next-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`107.9 tok/s`** |
| **Prefill Speed** | **`2,768 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks, 3-seed AST))** | **`93.1`** (`66/72 (seed-42: 96.9 / 23/24)`) — 3-seed AST: 83.3% Coding, 94.4% Math, 94.4% Tools, 100% 64K-110K LC, 0 truncs. Also powers 30/30 AIME 2025 & 26/32 LiveCodeBench v6 Hard with Cortheon! |
| **Warm Prefix Cache (8 GB RAM / 16 GB SSD Restart)** | **`3.15 s`** @ 116K (`14.2×` faster) · **`5.61 s`** after reboot (`8.1×` faster) |
| **Endurance Stability** | Repeated 15–27.7 min endurance soaks passed (`0.0 MiB` swap-out, `0` request errors, 100% visible answers) |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

## Verified Variants

- **Recommended Daily-Driver Caching (`CACHE_MODE=hot8g ./launch.sh`):** Enables `8 GB` hot RAM prefix cache — cuts 116K warm TTFT **`14.2×`** (`44.66 s → 3.15 s`, `114,688` tokens cached).
- **Restart-Proof SSD Cache (`CACHE_MODE=persistent ./launch.sh`):** `4 GB` hot + `16 GB` write-through paged SSD — restores `114,688` tokens across a full process reboot **`8.1×`** faster (`45.48 s → 5.61 s`, `102.1 / 2,797 tok/s`, 6/6 qualified).
- **256K Context (`CONTEXT_TOKENS=262144 TURBOQUANT_KV=1 ./launch.sh`):** Full `256K` window at **`103.2 tok/s` / `2,631` pref** (`6/6` qualified, `5/5` coding/tool audit).
- **Lossless A16 Prefill (`A8_PREFILL=0 ./launch.sh`):** **`106.6 tok/s` / `2,362` pref** (ideal for M3/M4 Max 128 GB).
- **4-Client Batch (`CONCURRENCY=4 TURBOQUANT_KV=1 ./launch.sh`):** Verified at `2,625.2 tok/s` aggregate prefill across 4×24K prompts (and powers our [`Cortheon 30/30 AIME & 26/32 LCB Hard`](../cortheon-test-time-scaling/README.md) stack!).

---

## Technical Details & Why These Settings Work

- `thinking_budget_tokens: 3072`: lifted Track B v2 **`+19.8 pts`** (`77.1 → 96.9`) and cut wall time `-32%` (`16.6m → 11.2m`).
- `qwen4_ple_ssd_offload: true`: streams the separate n-gram embedding table off NVMe SSD so all routed experts fit cleanly inside macOS's default `~107.5 GiB` Metal cap with `0.0 MiB` swap.
- `a8_prefill_enabled: true` + `turboquant_kv_enabled: false` + `mtp_adaptive_max_depth: 6`: peak `107.9 / 2,768 tok/s` with zero measured accuracy loss vs lossless `A16 + F16 KV`.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `Jundot/Qwen3.8-Flash-Next-oQ4e-mtp` | `b1fed839da5132038abb0e09ebf626064b7f8e21` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
