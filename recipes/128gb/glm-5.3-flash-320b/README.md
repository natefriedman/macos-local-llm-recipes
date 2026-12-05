# GLM-5.3-Flash 320B (`oMLX 0.8.0` `oQ2e` · 94% Resident · 128K)

> **🐘 320B SSD Expert Offload (`31.7–37.9 tok/s` 128K Lab · `0.0 MiB` Swap-Out)**  
> **Minimum Mac Memory:** `128GB` · **Verification:** Physically measured on 128 GB M5 Max · **Setup:** 🟡 Moderate (5 min · `oMLX 0.8.0`)

---

## Plain-English Summary

First sub-256 GB Apple Silicon recipe to qualify a **320-billion-parameter model at full 128K** inside macOS's default GPU limit with **`0.0 MiB` swap-out** — hitting **`31.7 tok/s` decode / `618 tok/s` prefill** in merged compliance ([`local-ai-registry #577`](https://github.com/sybil-solutions/local-ai-registry/pull/577)) and **`33.2–37.9 tok/s` decode / `662 tok/s` prefill** in Round 8 lab runs. **Honest buying advice:** on 128 GB Macs, 4-bit [`Qwen3.8-Flash-Next`](../qwen3.8-flash-next/README.md) (`96.9`, 3× faster) and 4-bit [`HY-4.0-Flash`](../hy-4.0-flash-220b/README.md) (`96.9`) decisively beat 2-bit `GLM-320B` (`83.3`, with real 2-bit syntax/arithmetic errors). Run this when you specifically want GLM-5.3-Flash's style or want to verify 320B SSD offloading.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`31.7–37.9 tok/s` 128K Lab, ~24–28 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟠 Tight on 128 GB (close heavy GPU apps; streams 6% of experts off internal NVMe SSD with `0.0 MiB` swap) |
| **Download Size** | `~103.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Verified on **`oMLX 0.8.0`** (`94%` residency + `--memory-guard aggressive`, merged in `local-ai-registry #577`, `0` swapouts). Works on M3/M4/M5 Max 128 GB+ (and runs 100% resident on 192–256 GB Ultra Macs). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.0`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download Jundot/GLM-5.3-Flash-oQ2e-mtp \
  --revision 1ded42263305c0389534aa9a0f8905d373ef1e19 \
  --local-dir ~/models/GLM-5.3-Flash-oQ2e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `GLM-5.3-Flash-oQ2e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed (128K Lab)** | **`37.9 tok/s`** R8 lab (`33.2–37.9` range; **`31.7 tok/s`** merged `#577` compliance) |
| **Prefill Speed (128K Lab)** | **`662 tok/s`** R8 lab (`618 tok/s` merged `#577` compliance) |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`83.3`** (`19/24`) — TB=3072 jumped +17.7 pts (65.6 -> 83.3) & -40% wall time (56.5m -> 33.8m), 0 truncs; still showed 3 genuine 2-bit coding/arithmetic errors. |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** (`0` swapouts) |

---

## Technical Details & Why These Settings Work

- `--memory-guard aggressive` + `moe_expert_offload_resident_fraction: 0.94`: eliminated **`2,082 → 0`** throttle events and boosted prefill **`3.7×`** (`182 → 682 tok/s`) with `0.0 MiB` swap!
- `turboquant_kv_enabled: false`: GLM uses its native MLA latent/indexer cache.
- Pinned to **`oMLX 0.8.0`** (`#577` merged compliance: `31.7 / 618`, `106,217`-token `kit_needle` PASS, `107.37 GiB` wired, `0` swapouts).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `Jundot/GLM-5.3-Flash-oQ2e-mtp` | `1ded42263305c0389534aa9a0f8905d373ef1e19` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
