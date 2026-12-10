# Inkling-2-Mini 4-Bit (`oMLX 0.8.4` `oQ4e` & `mlx-serve` + `DFlash2` · 256K)

> **🏆 Highest Intelligence Under 64 GB (`92.7` Track B v2!)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4` or `mlx-serve 26.11.4`)

---

## Plain-English Summary

The **#1 smartest sub-64 GB model we tested**! On `oMLX 0.8.4` (`oQ4e + A8 + MTP + TB=3072`), `Inkling-2-Mini` scored **`92.7 / 100` (`22/24`, `87.5%` Coding, `100%` Tools, `100%` 64K–110K LC, `0` truncations)** at **`106.0 tok/s`** (~80 words/sec) — plus built-in Vision! Prefer raw single-stream long-context speed? Our `mlx-serve 26.11.4` + `DFlash2` variant below hits **`130.7 tok/s`** (`MLX_SERVE_INKLING2_TREE=0`), **`116.8 tok/s` @ 64K**, and **`98.6 tok/s` @ 116K**.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`103–131 tok/s`, ~77–98 words/sec on M5 Max) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB; 🟢 Plenty on 36 GB–64 GB+ Macs |
| **Download Size** | `~16.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | Set `a8_prefill_enabled: false` on **M1–M4** Macs (keep `true` on **M5**). `mlx-serve` + `DFlash2` runs cleanly across M1–M5. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4 (plus `mlx-serve 26.11.4` DFlash2 option)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download mlx-community/Inkling-2-Mini-oQ4e-mtp \
  --revision 3eea042751cd296b7266628a8342c1749242e1fe \
  --local-dir ~/models/Inkling-2-Mini-oQ4e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Inkling-2-Mini-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`103.2 tok/s`** |
| **Prefill Speed** | **`1,829 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`92.7`** (`22/24`) — oMLX 0.8.4 oQ4e TB=3072: 87.5% Coding, 83.3% Math, 100% Tools, 100% 64K-110K LC, 0 truncs. mlx-serve 4-bit + DFlash2: 104.7 Lab / 130.7 chain / 116.8 @64K / 87.5 uncapped. |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **`Splash 1.8.0` + `DFlash2` (`128K`, `TB=3072`, `2026-12-10`):** Using the same `mlx-community/Inkling-2-Mini-4bit@9c0e2960` + `incoai/Inkling-2-Mini-DFlash2@4f9088ea` weights on `Splash 1.8.0` (`--thinking-token-budget 3072`) scored **`88.9` (`62/72`, `1` trunc)** across 3-seed Track B v2 at **`176.3 tok/s` short / `155.31 tok/s` LC** (`+12%` decode and `+27%` LC decode over `mlx-serve 26.11.4`, `0.0 MiB` swap-out).
- **`mlx-serve 26.11.4` + `DFlash2` Speed Variant (`130.7 tok/s` chain / `116.8 @64K` / `98.6 @116K` · `87.5` Track B `TB=3072` @ `153.8 / 119.5 tok/s` · 15-min soak passed):**
  Download `mlx-community/Inkling-2-Mini-4bit@9c0e2960609ba7cb40daf92c6f7bf8ed56e1dd62` (`16 GiB`) and `incoai/Inkling-2-Mini-DFlash2@4f9088ea66c21f2b99ed657d1941c306b03e84d2` (`0.94 GiB`), symlink the drafter into `<model>/drafter` (required by `plugins/inkling2`!), and launch:
  ```bash
  MLX_SERVE_INKLING2_TREE=0 mlx-serve --model ~/models/Inkling-2-Mini-4bit --serve --host 127.0.0.1 --port 8080 --ctx-size 262144 --no-pld --no-plugins --warmup-full --prefix-cache-entries 0
  ```
  *Keep `f16` KV (default) — uncompressed KV beat `--kv-quant 8` by `+47%` @ 64K and `+84%` @ 116K under DFlash2 verify! Note: upstream `ddalcu/mlx-serve#1355` tracks occasional long-agent-session token corruption on `26.11.4` where `oMLX` stays clean.*

---

## Technical Details & Why These Settings Work

- `thinking_budget_tokens: 3072` + `a8_prefill_enabled: true` + `mtp_enabled: true`: delivers the `92.7` (`22/24`) quality crown with `0` truncations.
- `loopcd_enabled: false`: our A/B study showed LoopCD tied accuracy (`4/5`) while adding `+21.5%` wall time.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Inkling-2-Mini-oQ4e-mtp` | `3eea042751cd296b7266628a8342c1749242e1fe` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
