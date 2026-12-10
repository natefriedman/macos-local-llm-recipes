# Inkling-2-Mini (`TensorFold 1.4.2` EXL3 V2 `2.67 bpw` + `DFlash2` · 256K)

> **⚡ #1 Fast High-Intelligence (`92.0` 3-Seed Track B · `9.4 GiB` Footprint · `25/30` Cortheon AIME!)**  
> **Minimum Mac Memory:** `24GB` · **Verification:** Measured on 128 GB M5 Max · Fits 24 GB+ Macs (`local-ai-registry #654`) · **Setup:** 🟡 Moderate (2 min · prebuilt `TensorFold 1.4.2`)

---

## Plain-English Summary

Inside a **`9.4 GiB` download** with native **Vision**, `Inkling-2-Mini EXL3 V2` (`@d3319e99`, `2.67 bpw + DFlash2 r4`) on official prebuilt **`TensorFold v1.4.2`** scored **`92.0` (`65/72`, `0` truncations)** on 3-seed AST Track B v2 (`TB=3072`) — our highest Inkling EXL3 3-seed score — while qualifying `6/6 ×2` at 256K (**`135.5 tok/s` median (`105.9–165.0`, `n=2`) decode / `1,541 tok/s` prefill**, `0.0 MiB` swap-out, `229.8K` 80%-depth `kit_needle` PASS in [`#654`](https://github.com/sybil-solutions/local-ai-registry/pull/654)).

On the earlier V1 (`2.49 bpw`, `@4817f552`) weights, this same 9.4 GiB footprint also hit `375.6 tok/s` `n=8` parallel concurrency (`+42.7%` vs `mlx-serve`) and solved **`25/30` (`83.3%`)** on official AIME 2025 via Cortheon!

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`105.9–165.0 tok/s` Lab on M5 Max; ~45–60 tok/s on M5 Base 24 GB; lower on M2–M4 without NAX) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 24 GB (`~10.5–12.5 GiB` GPU footprint); 🟢 Plenty of room on 32 GB+ Macs |
| **Download Size** | `~9.4 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | **Best on Apple M5 (NAX):** uses Q8 NAX dense weights (`~9.6 GiB` resident). On **24 GB+ M2–M4**, TensorFold expands Block-FP8 dense weights to BF16 (`~11.2 GiB` resident) — fits cleanly in 24 GB+ with lower decode speed. (On 16 GB Macs, use [`16gb/inkling-2-mini-ora`](../../16gb/inkling-2-mini-ora/README.md).) |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`TensorFold v1.4.2`)
Follow [`engines/tensorfold.md`](../../../engines/tensorfold.md) to install prebuilt **`TensorFold v1.4.2`** (`tensorfold-1.4.2-macos-arm64.tar.gz`, takes ~1 minute once — no Zig build required).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download grant-ai/Inkling-2-Mini-EXL3 \
  --revision d3319e990944b0d5dd6478cd6b1d14ce1907a412 \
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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (`TensorFold 1.4.2`, EXL3 V2, `n=2`)** | **`6/6 ×2`** — Pass 1: `105.9 / 1,541` · Pass 2: **`165.0 / 1,541`** · median **`135.5 / 1,541`** · **`0.0 MiB` swap-out** |
| **256K Compliance (`#654`, EXL3 V2)** | **`6/6`** (`105.7 / 1,493` · `229.8K` 80%-depth `kit_needle` PASS · `0.0 MiB` swap-out) |
| **3-Seed Track B v2 (`TensorFold 1.4.2`, V2, `72` tasks, `TB=3072`)** | **`92.0`** (**`65/72`**, **`0` truncations** @ `125.2` short / `73.06` LC tok/s, `0.0 MiB` swap-out) |
| **`TF_METAL4` Paired A/B (`1.4.2`, V2)** | `184.1 → 183.9 tok/s` (`-0.09%`), bit-identical **`3/3` SHA parity** |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

## Verified Variants

- **EXL3 V1 (`grant-ai/Inkling-2-Mini-EXL3@4817f55213852ac0d34f18c6d289dec8ddef07d2`, `2.49 bpw` on `TensorFold 1.3.7`):** Verified `6/6 ×2` (`114.0–145.7` dec / `1,840–1,864` pref, `117.2 @64K`, `101.4 @116K`), 3-seed Track B v2 **`90.3` (`63/72`, `1` trunc @ `175.7 / 106.9 tok/s`)**, **`375.6 tok/s`** `n=8` aggregate (`+42.7%` vs `mlx-serve`), and **`25/30` (`83.3%`)** standalone Cortheon AIME 2025 (`61.7 s`, `0` swap-outs) plus our [`SpecVerify` 29/30 AIME dual-server recipe](../../128gb/cortheon-test-time-scaling/README.md).

---

## Technical Details & Why These Settings Work

- `--thinking-budget 3072`: eliminates truncations (`0/72` on EXL3 V2) while holding `92.0` (`65/72`) 3-seed frontier accuracy.
- Bundled NVFP4 `DFlash2` drafter activates automatically.
- For parallel agents or Cortheon ReasonForge/SpecVerify, set `--parallel 8`.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `grant-ai/Inkling-2-Mini-EXL3` *(V2 `2.67 bpw`, default)* | `d3319e990944b0d5dd6478cd6b1d14ce1907a412` | Full repo directory |
| `grant-ai/Inkling-2-Mini-EXL3` *(V1 `2.49 bpw`)* | `4817f55213852ac0d34f18c6d289dec8ddef07d2` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
