# Nemotron-3.5-Lightning-30B-A3B (`TensorFold 1.4.2` MLX 4-bit + MTP · 256K)

> **🚀 All-Time M5 Max 6/6 Lab Decode Peak (`307.1 tok/s` · `266.2 tok/s` med · `281.0 / 277.2 tok/s` 3-Seed Track B)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs (`local-ai-registry #638` merged) · **Setup:** 🟡 Moderate (2 min · prebuilt `TensorFold 1.4.2`)

---

## Plain-English Summary

Our **all-time fastest verified Mac 6/6 Lab decode peak**: **`307.1 tok/s`** (`266.2 tok/s` median across `225.2–307.1`, `n=2`, `2,157–2,239` prefill, `0.0 MiB` swap-out) on official prebuilt **`TensorFold v1.4.2`** — no Zig source build required!

Across a **3-seed 72-task Track B v2** benchmark (`TB=4096`), `TensorFold 1.4.2` sustained **`281.03 tok/s` short / `277.24 tok/s` long-context** (`75.0`, `53/72`, `5` truncations, `0.0 MiB` swap-out). Paired `TF_METAL4=0` vs `TF_METAL4=1` A/B confirmed bit-identical output (`3/3` SHA parity) within `+0.05%` (`291.4 → 291.6 tok/s`).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`225.2–307.1 tok/s` Lab, `281 tok/s` Track B on M5 Max; ~150 tok/s on M4/M5 Pro; ~85–110 tok/s on M1–M3 Pro) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 32 GB (~19.5 GiB); 🟢 Plenty on 36 GB–64 GB+ Macs |
| **Download Size** | `~17.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs across **M1–M5** Macs via official prebuilt `TensorFold v1.4.2`; M5 NAX delivers the full `280–307 tok/s` peak. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`TensorFold v1.4.2`)
Follow [`engines/tensorfold.md`](../../../engines/tensorfold.md) to install prebuilt **`TensorFold v1.4.2`** (`tensorfold-1.4.2-macos-arm64.tar.gz`, takes ~1 minute once).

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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (`TensorFold 1.4.2`, `n=2`)** | **`6/6 ×2`** — Pass 1: **`307.1 / 2,157`** · Pass 2: **`225.2 / 2,239`** · median **`266.2 / 2,198`** · **`0.0 MiB` swap-out** |
| **6-Gate Qualification (`TensorFold 1.3.7`, `#638` merged)** | **`6/6 ×2`** (`234.0–288.9 / 2,204–2,213`) + compliance (`279.7 / 2,117` + `121.2K` needle) + 15m soak |
| **3-Seed Track B v2 (`TensorFold 1.4.2`, `72` tasks, `TB=4096`)** | **`75.0`** (**`53/72`**, `5` truncations @ **`281.03`** short / **`277.24`** LC tok/s, `0.0 MiB` swap-out) *(prior single-seed `1.3.7`: `78.1` `18/24` @ `TB=4096`, `74.0` `17/24` @ `TB=3072`)* |
| **Cortheon AIME 2025 (30 problems, `c=8`)** | **`17/30` (`56.7%`)** vs `11/30` (`36.7%`) vanilla (`+20.0 pts`, `86.8s` avg wall, `11.97` avg calls) |
| **Long-Context Decode (`1.3.7` 64K / 116K)** | **`281.7 tok/s`** @ 64K · **`227.9 tok/s`** @ 116K |
| **`TF_METAL4` Paired A/B (`1.4.2`)** | `291.4 → 291.6 tok/s` (`+0.05%`), bit-identical **`3/3` SHA parity** |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--thinking --thinking-budget "${THINKING_BUDGET:-4096}"`: caps runaway reasoning chains while sustaining ~280 tok/s across both short and long contexts.
- Bundled `mtp-4bit.safetensors` activates automatically for near-300 tok/s hybrid-state speculative decode.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `TensorFold/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-MLX-4bit` | `d9d758fb83953437f7263256b0d96157e2a348b8` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
