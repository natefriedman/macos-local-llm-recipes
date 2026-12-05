# LFM2.5-24B-A2B (`mlx-serve` `MLX 6-bit` · 128K)

> **⚡ Fastest Cold Prompt Reader (`5,265 tok/s` true server prefill!)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max (`local-ai-registry #654`) · Fits 32–36 GB+ Macs · **Setup:** 🟡 Moderate (3 min · `mlx-serve 26.12.1+`)

---

## Plain-English Summary

Ingests massive prompts faster than almost anything else on macOS — **`5,265 tok/s` true server prefill** (reads a 92,000-token book in ~17 seconds!) and streams at **`161.1 tok/s`** (`+40.1%` decode & `~1.94×` prefill vs `mlx-lm`), scoring `100%` on Math and Tools (`68.8` overall on Track B v2).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`161.1 tok/s`, ~120 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB (`18.2 GiB` RSS); 🟢 Plenty on 36 GB+ |
| **Download Size** | `~18.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs cleanly across **M1–M5** Macs. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`mlx-serve`)
Follow [`engines/mlx-serve.md`](../../../engines/mlx-serve.md) to install **`mlx-serve 26.11.4`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM2.5-24B-A2B-MLX-6bit \
  --revision 1deec53eb49571e21cdcbf82fd5839248f07ed88 \
  --local-dir ~/models/LFM2.5-24B-A2B-MLX-6bit
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `LFM2.5-24B-A2B-MLX-6bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`v26.11.4`: `161.1 / 3,910`) + **`v26.12.1` compliance** (`164.3 / 3,247` + `109.6K` `kit_needle` PASS, `0` swap · `local-ai-registry #654`) |
| **Decode Speed** | **`164.3 tok/s`** (`v26.12.1`) · `161.1 tok/s` (`v26.11.4`) |
| **Prefill Speed** | **`3,910 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`68.8`** (`17/24`) — 100% Math, 100% Tools, 50% Coding, 25% 64K-110K synthesis; 168.0 short / 106.5 LC tok/s. |
| **True Server Prefill** | **`5,265 tok/s`** |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- Isolated `$HOME/.mlx-serve/model-settings.json` with `enable_thinking: true`: ensures separate reasoning passes all 6 gates cleanly.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM2.5-24B-A2B-MLX-6bit` | `1deec53eb49571e21cdcbf82fd5839248f07ed88` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
