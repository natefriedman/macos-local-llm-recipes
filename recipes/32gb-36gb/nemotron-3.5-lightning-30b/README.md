# Nemotron-3.5-Lightning-30B-A3B (`MLX 4-bit + MTP` · 256K)

> **🚀 All-Time M5 Max Speed Record (`288.9 tok/s`!)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🔴 Advanced (5–10 min · `TensorFold 1.3.7` Zig build)

---

## Plain-English Summary

Our **all-time fastest verified Mac speed record**: **`288.9 tok/s`** (~215 words per second!) on M5 Max Lab decode, still holding **`281.7 tok/s` at 64K** and **`227.9 tok/s` at 116K** (`3,887 tok/s` prefill at 64K)! Finishes our entire 24-task hard Track B v2 frontier benchmark in just **`6.0 minutes`** (`74.0`, `100%` Tools, `83.3%` Math at `TB=3072` — beating `LFM2.5-24B 6-bit` on *both* speed and intelligence).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`288.9 tok/s`, ~215 words/sec on M5 Max; ~150 tok/s on M4 Pro / M5 Pro; ~85–110 tok/s on M1–M3 Pro) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB (~19.5 GiB); 🟢 Plenty on 36 GB–64 GB+ Macs |
| **Download Size** | `~17.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs across **M1–M5** Macs via native Metal `TensorFold`; M5 NAX delivers the full `280+ tok/s` peak. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`TensorFold`)
Follow [`engines/tensorfold.md`](../../../engines/tensorfold.md) to install **`TensorFold 1.3.7 (`inkling2-exl3` @ `438a2ced`)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download TensorFold/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit \
  --revision d9d758fb83953437f7263256b0d96157e2a348b8 \
  --local-dir ~/models/Nemotron-3.5-Lightning-30B-4bit
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** + **15-min stability soak passed** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`288.9 tok/s`** |
| **Prefill Speed** | **`2,213 tok/s`** |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`78.1`** (`18/24`, default `TB=4096` in `launch.sh` @ `274.1 / 283.6 tok/s`, `1` trunc) · optional `THINKING_BUDGET=3072`: **`74.0`** (`17/24` @ `282.8 / 293.0 tok/s`, `11.5s` med wall) |
| **Cortheon AIME 2025 (30 problems, `c=8`)** | **`17/30` (`56.7%`)** vs `11/30` (`36.7%`) vanilla (`+20.0 pts`, `86.8s` avg wall, `11.97` avg calls) |
| **Long-Context Decode (64K / 116K)** | **`281.7 tok/s`** @ 64K · **`227.9 tok/s`** @ 116K |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--thinking --thinking-budget "${THINKING_BUDGET:-4096}"`: `launch.sh` defaults to `4096` (`78.1` / `18/24` Track B v2); override with `THINKING_BUDGET=3072 ./launch.sh` for the tighter `6.0 min` wall-time arm (`74.0`, `17/24`).
- Bundled `mtp-4bit.safetensors` delivers near-300 tok/s hybrid-state speculative decode even at 64K–116K!

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `TensorFold/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit` | `d9d758fb83953437f7263256b0d96157e2a348b8` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
