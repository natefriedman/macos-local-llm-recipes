# HY-4.0-Flash 220B + 64B SSD Engram (`oMLX 0.8.4` `oQ4h` + `DFly2` · 128K)

> **🥇 Tied #1 Overall Intelligence (`96.9` Track B v2) + Vision**  
> **Minimum Mac Memory:** `128GB` · **Verification:** Physically measured on 128 GB M5 Max · **Setup:** 🟡 Moderate (5 min · `oMLX 0.8.4`)

---

## Plain-English Summary

**Tied `Qwen3.8-Flash-Next` for #1 single-seed intelligence (`96.9 / 100`, `23/24`, `0` truncations)** on Track B v2 — nailing `87.5%` Coding, `100%` Math, `100%` Tools, and `100%` 64K–110K Synthesis *plus* Vision! Streams at **`35.6 tok/s` Lab / `47.6` short / `53.0` LC** (`1,159` prefill — **+44.7% faster decode and +95.1% faster prefill** than an NVIDIA DGX Spark GB10 128 GB!) and passed a 20-minute endurance soak with `0.0 MiB` swap.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`35.6–53.0 tok/s`, ~35 words/sec on M5 Max) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟠 Tight on 128 GB (close heavy GPU apps/other servers; needs ~160 GiB free SSD for download + headroom) |
| **Download Size** | `~123.4 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ✅ Supported |
| **Chip Compatibility** | Runs across **M3/M4/M5 Max 128 GB+** (does not require M5 `A8`!). Requires internal NVMe SSD for fast 64B Engram offload. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4 (required)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download Jundot/Hy4-flash-oQ4h-mtp \
  --revision 6255edf3c073313496b68b5b4405bc3837ec391a \
  --local-dir ~/models/Hy4-flash-oQ4h-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Hy4-flash-oQ4h-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`35.6 tok/s`** |
| **Prefill Speed** | **`1,159 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`96.9`** (`23/24`) — TB=3072: 87.5% Coding, 100% Math, 100% Tools, 100% 64K-110K LC, 0 truncs, 38.2s median task time. |
| **Endurance Stability** | 20-min endurance soak passed (0.0 MiB swap) |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `turboquant_kv_enabled: true` (4-bit): **required** at 128K under macOS's default wired limit (uncompressed KV tripped swapout guards during 128K Lab; 4-bit TQ KV ran with `0.0 MiB` swap and zero warnings!).
- `hy4_engram_ssd_offload: true` + `--memory-guard aggressive` + `mtp_enabled: true` (DFly2): keeps all 220B MoE active weights hot with clean SSD Engram reads.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `Jundot/Hy4-flash-oQ4h-mtp` | `6255edf3c073313496b68b5b4405bc3837ec391a` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
