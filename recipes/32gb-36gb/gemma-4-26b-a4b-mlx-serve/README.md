# Gemma 4 26B-A4B (`mlx-serve 26.12.1+` `QAT4` + Vision + Drafter · 256K)

> **🚀 Fastest 4-Bit Multimodal Gemma (`126.3–130.9 tok/s` Lab · `84.4` Track B v2)**  
> **Minimum Mac Memory:** `32GB–36GB` · **Verification:** Measured on 128 GB M5 Max (merged in [`local-ai-registry #638`](https://github.com/sybil-solutions/local-ai-registry/pull/638)) · **Setup:** 🟡 Moderate (2 min · `mlx-serve 26.12.1+`)

---

## Plain-English Summary

Promoted from experimental after **`mlx-serve v26.12.1` fixed Gemma 4's `--reasoning-budget` parser (`#1445`)**! Running Google's 4-bit QAT **Gemma 4 26B-A4B** with its official assistant drafter on `mlx-serve 26.12.1+` delivers **`126.3–130.9 tok/s` decode** (`130.3` / `130.9` lab passes; `126.3 / 982` merged compliance, `0.0 MiB` swap-out), native **Vision**, a clean **15-minute endurance soak**, and **`84.4` (`20/24`, `100%` Math & Tools, `75%` LC, `trunc=1`)** on Track B v2 — ahead of `oMLX 0.8.4` (`80.2`) on both speed and single-seed score.

*(Prefer `oMLX 0.8.4` with higher `1,446 tok/s` prefill? See [`recipes/32gb-36gb/gemma-4-26b-a4b-qat4/`](../gemma-4-26b-a4b-qat4/README.md).)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`126–131 tok/s` on M5 Max; ~65–75 tok/s on M4 Pro) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB; 🟢 Plenty on 36 GB+ |
| **Download Size** | `~15.8 GiB` |
| **Vision (Images)** | ✅ Supported natively |
| **Chip Compatibility** | Runs on **M1–M5** Macs (`macOS 15+`). Always sample Gemma 4 with `temperature=1.0, top_p=0.95, top_k=64`. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`mlx-serve 26.12.1+`)
Follow [`engines/mlx-serve.md`](../../../engines/mlx-serve.md) to install **`mlx-serve v26.12.1` or `v26.12.2`** (takes ~2 minutes once).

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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`130.9 / 1,071` & `130.3`; compliance `126.3 / 982`, `0` swapouts · merged in `local-ai-registry #638`) |
| **15-Min Endurance Soak** | **PASS** — `0.0 MiB` swap growth |
| **Intelligence (Track B v2, `v26.12.1`, `RB=3072`)** | **`84.4`** (`20/24`, `trunc=1`) — `100%` Math, `100%` Tools, `75%` LC, `62.5%` Coding @ `126.11` short / `77.32` LC tok/s |

---

## Technical Details & Why These Settings Work

- `--reasoning-budget 3072` (on `mlx-serve 26.12.1+`): fixes upstream `#1445` (`<|channel>thought` / `<channel|>` token boundary), lifting Track B v2 by **`+24.0 pts` (`60.4 → 84.4`)** over uncapped `26.11.4`!
- `--drafter google/gemma-4-26B-A4B-it-assistant`: native speculative drafting keeps full Vision intact while accelerating decode past `126 tok/s`.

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
