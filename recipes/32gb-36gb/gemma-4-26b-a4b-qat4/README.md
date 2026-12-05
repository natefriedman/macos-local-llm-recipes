# Gemma 4 26B-A4B (`oMLX 0.8.4` `QAT4` + Vision + `VLM MTP` · 256K)

> **🖼️ Best 4-Bit Multimodal Gemma with Working Thinking Budgets**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4`)

---

## Plain-English Summary

Full 4-bit QAT **multimodal Gemma 4 26B** with native vision and Google's cross-attention assistant drafter! Streams at **`83.2 tok/s` Lab / `122.4 tok/s` short** (`1,446` prefill) on M5 Max, and `oMLX 0.8.4`'s `TB=3072` thinking budget lifted its Track B v2 score **`+19.8 pts` (`60.4 → 80.2`, `100%` Tools, `83.3%` Math)** compared to uncapped `mlx-serve`.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`83.2–122.4 tok/s` on M5 Max; ~45–60 tok/s on M4 Pro) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB; 🟢 Plenty on 36 GB+ |
| **Download Size** | `~15.8 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | Runs on **M1–M5** (`a8_prefill_enabled: false` already set). Always use `temperature=1.0, top_p=0.95, top_k=64` on Gemma 4. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit \
  --revision aa5e2e50376f54254d503276ca2222ea8569b95e \
  --local-dir ~/models/gemma-4-26B-A4B-it-QAT-MLX-4bit

hf download google/gemma-4-26B-A4B-it-assistant \
  --revision 6e5aaaf4c42b98394530b8fda2e95cadd65c151c \
  --local-dir ~/models/gemma-4-26B-A4B-it-assistant
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `gemma-4-26B-A4B-it-QAT-MLX-4bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`83.2 tok/s`** |
| **Prefill Speed** | **`1,446 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`80.2`** (`19/24`) — TB=3072 jumped +19.8 pts over mlx-serve uncapped (60.4): 62.5% Coding, 83.3% Math, 100% Tools, 75% LC. |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `vlm_mtp_enabled: true` + `vlm_mtp_draft_model`: activates Google's cross-attention assistant drafter cleanly with Vision intact.
- `thinking_budget_tokens: 3072`: works reliably on `oMLX 0.8.4` (`80.2` Track B v2, `19/24`). *(Note: `mlx-serve v26.12.1` also fixed `--reasoning-budget 3072` for Gemma 4 — see our promoted **[`gemma-4-26b-a4b-mlx-serve`](../gemma-4-26b-a4b-mlx-serve/README.md)** recipe at `130.9 tok/s` and **`84.4`** Track B v2!)*

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit` | `aa5e2e50376f54254d503276ca2222ea8569b95e` | Full repo directory |
| `google/gemma-4-26B-A4B-it-assistant` | `6e5aaaf4c42b98394530b8fda2e95cadd65c151c` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
