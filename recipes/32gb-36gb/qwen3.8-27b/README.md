# Qwen3.8-27B (`oMLX 0.8.0` `oQ4e-mtp` · 256K)

> **💎 Battle-Tested 256K Dense 27B (13/13 Soaks · Beats M5 Ultra 2.5×)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.0`)

---

## Plain-English Summary

Rock-solid 256K dense 27B with Vision that ran **2.5× faster than the upstream 256 GB M5 Ultra recipe** (`72.9 tok/s` A8 / `54.2 tok/s` A16 lossless vs `29.2 tok/s`) and passed **13/13 consecutive endurance soaks** with zero swap. Scored **`83.3` (`19/24`, `100%` Tools, `100%` 64K–110K LC, `0` truncs)** with `TB=3072`.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`72.9 tok/s` A8 / `54.2 tok/s` A16 on M5 Max) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB; 🟢 Plenty on 36 GB+ |
| **Download Size** | `~16.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | Set `a8_prefill_enabled: false` on **M1–M4** Macs (lossless A16 mode). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.0`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download Jundot/Qwen3.8-27B-oQ4e-mtp \
  --revision 836759eefbef7ef588a5ffd44cc59a640808f944 \
  --local-dir ~/models/Qwen3.8-27B-oQ4e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen3.8-27B-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`72.9 tok/s`** |
| **Prefill Speed** | **`486 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`83.3`** (`19/24`) — TB=3072 jumped +5.2 pts (78.1 -> 83.3) and cut runtime -34% (30.7m -> 20.4m), 0 truncs. |
| **Endurance Stability** | 13/13 consecutive soaks passed (0.0 MiB swap) |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `a8_prefill_enabled: true` + `mtp_enabled: true` (`max_depth: 4`): 1.8×–3.1× faster than prior M5 Max recipes.
- `qwen35_ane_prefill_enabled: false`: ANE prefill was slower/less reliable than GPU A8 on M5 Max.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `Jundot/Qwen3.8-27B-oQ4e-mtp` | `836759eefbef7ef588a5ffd44cc59a640808f944` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
