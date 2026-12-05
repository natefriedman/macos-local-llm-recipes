# Inkling-2-Mini (`EXL3 2.49 bpw` + `DFlash2` · 256K)

> **⚡ #1 Fast High-Intelligence (9.4 GiB Footprint · 25/30 Cortheon AIME!)**  
> **Minimum Mac Memory:** `24GB` · **Verification:** Measured on 128 GB M5 Max · Fits 24 GB+ Macs (see M5 vs M1–M4 note) · **Setup:** 🔴 Advanced (5–10 min · `TensorFold 1.3.7` Zig build)

---

## Plain-English Summary

One of the most extraordinary efficiency achievements in local AI: inside a **`9.4 GiB` download**, `Inkling-2-Mini EXL3 + DFlash2` matched 4-bit MLX dead-even in accuracy (`87.5` uncapped → **`90.6` seed-42 / `90.3` 3-seed** at `TB=3072`), hit **`145.7 tok/s` Lab** and **`180.3 tok/s`** short decode on M5 Max (matching/beating published 64-core M5 Ultra speeds at 32K–64K on half the bandwidth!), dominated `n=8` parallel concurrency at **`375.6 tok/s`** (`+42.7%` over `mlx-serve`), and solved **`25/30` (`83.3%`)** on official AIME 2025 via Cortheon!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`145.7–180.3 tok/s` on M5 Max; ~45–60 tok/s on M5 Base 24 GB; lower on M2–M4 without NAX) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 24 GB (`~10.5–12.5 GiB` GPU footprint); 🟢 Plenty of room on 32 GB+ Macs |
| **Download Size** | `~9.4 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | **Best on Apple M5 (NAX):** uses Q8 NAX dense weights (`~9.6 GiB` resident) and full NAX tensor speed. On **24 GB+ M2–M4**, TensorFold expands Block-FP8 dense weights to BF16 (`~11.2 GiB` resident) — fits cleanly in 24 GB+ with lower decode speed. (On 16 GB pre-M5, see [`experimental/`](../../experimental/README.md).) |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`TensorFold`)
Follow [`engines/tensorfold.md`](../../../engines/tensorfold.md) to install **`TensorFold 1.3.7 (`inkling2-exl3` @ `438a2ced`)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download grant-ai/Inkling-2-Mini-EXL3 \
  --revision 4817f55213852ac0d34f18c6d289dec8ddef07d2 \
  --local-dir ~/models/Inkling-2-Mini-EXL3
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Inkling-2-Mini-EXL3`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** + **15-min stability soak passed** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`145.7 tok/s`** |
| **Prefill Speed** | **`1,864 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks, 3-seed AST))** | **`90.3`** (`63/72 (seed-42: 90.6 / 21/24)`) — 100% Math, 100% 64K-110K LC, 94.4% Tools, 66.7% Coding; 15.2s median task wall. Cortheon AIME 2025: 25/30 (83.3%) in 61.7s! |
| **Long-Context Decode (64K / 116K)** | **`117.2 tok/s`** @ 64K · **`101.4 tok/s`** @ 116K |
| **8-Client Parallel Aggregate (`n=8`)** | **`375.6 tok/s`** (`+42.7%` vs `mlx-serve`) |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **High-Concurrency / Cortheon Variant (`--parallel 8 --context 131072`):** Hits **`375.6 tok/s` aggregate** (`452.6` code) and powers our [`SpecVerify` dual-server 29/30 AIME recipe](../../128gb/cortheon-test-time-scaling/README.md)!
- **EXL3 V2 (`grant-ai/Inkling-2-Mini-EXL3@d3319e99`, `2.67 bpw + DFlash2 r4` on upstream `TensorFold@f38491ee`):** Verified `6/6` compliance with `0` swapouts (`105.7 / 1,493` + `229.8K` 80%-depth `kit_needle` PASS — open in `local-ai-registry #654`). Across the same 3-seed 72-task AST Track B v2 suite (`TB=3072`), V2 eliminated our lone truncation (**`0` truncs** vs `1`) and scored **`88.9` (`62/72`)** at **`131.6 tok/s` short / `79.1` LC** vs. V1's **`90.3` (`63/72`)** at **`175.7 / 106.9 tok/s`**. V1 remains our pinned speed champion here.

---

## Technical Details & Why These Settings Work

- `--thinking-budget 3072`: eliminates truncations (`3 → 0` on seed-42) and completes all 24 hard tasks in just `7.0 minutes`.
- Bundled NVFP4 `DFlash2` drafter activates automatically (`145.7` Lab, `117.2 @64K`, `101.4 @116K`).
- For parallel agents or Cortheon ReasonForge/SpecVerify, set `--parallel 8` (`375.6 tok/s` pooled aggregate, `452.6` on code!).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `grant-ai/Inkling-2-Mini-EXL3` | `4817f55213852ac0d34f18c6d289dec8ddef07d2` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
