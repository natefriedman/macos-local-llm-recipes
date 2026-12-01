# DeepSeek-V4-Flash 0731 284B (`mlx-serve` `ds4` `IQ2XXS` · 128K)

> **🧠 284B Resident Metal (`43.1 tok/s` · +56% Over Published Reference)**  
> **Minimum Mac Memory:** `128GB` · **Verification:** Physically measured on 128 GB M5 Max (also fits 96 GB Macs at shorter contexts) · **Setup:** 🟡 Moderate (3 min · `mlx-serve 26.11.4` single binary)

---

## Plain-English Summary

Runs a **284-billion-parameter DeepSeek model 100% resident in laptop RAM** at **`43.1 tok/s`** (~32 words/sec, **+56% faster** than antirez's published `27.6 tok/s` M5 Max reference and within 5% of an NVIDIA DGX Spark GB10!). Scored **`87.5` (`20/24`)** on Track B v2 even *uncapped* (`100%` Math, `100%` Tools, `100%` 64K–110K LC — beating 2-bit 320B GLM!).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`43.1 tok/s`, ~32 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 128 GB (`80.8 GiB` resident — leaves ~47 GiB for macOS, browser & IDE!) |
| **Download Size** | `~80.8 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs cleanly on **M3/M4/M5 Max 128 GB+** via `mlx-serve`'s embedded `ds4` Metal backend. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`mlx-serve`)
Follow [`engines/mlx-serve.md`](../../../engines/mlx-serve.md) to install **`mlx-serve 26.11.4 (embedded `ds4` Metal engine)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download antirez/deepseek-v4-gguf \
  DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731.gguf \
  --revision f71f23d552d664e523b422157b2befbf74040380 \
  --local-dir ~/models/deepseek-v4-flash-0731
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`43.1 tok/s`** |
| **Prefill Speed** | **`515 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`87.5`** (`20/24`) — Uncapped: 100% Math, 100% Tools, 100% 64K-110K LC, 50% Coding (all 4 misses were uncapped length/empty truncations). |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--no-ds4-mtp`: counterintuitively ran **`+10.5%` faster** (`43.1` vs `38.7–39.4 tok/s`) because skipping the 3.6 GiB MTP sidecar prevented prefill chunks from downgrading `8192 → 4096`!
- Isolated `$HOME/.mlx-serve/model-settings.json` enables `enable_thinking: true` cleanly.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `antirez/deepseek-v4-gguf` | `f71f23d552d664e523b422157b2befbf74040380` | `DeepSeek-V4-Flash-IQ2XXS-w2Q2K-AProjQ8-SExpQ8-OutQ8-chat-v2-imatrix-0731.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
