# Groot-19B-A3B (`Q4_K_M` · 256K)

> **🏆 #1 Easy-Setup Frontier 19B Workhorse (`91.3` 3-Seed Track B v2)**  
> **Minimum Mac Memory:** `24GB` · **Verification:** Measured on 128 GB M5 Max · Fits 24 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

The **easiest, highest-scoring model under 12 GiB** for any 24 GB+ Mac. Installs via Homebrew `llama.cpp` in minutes, confirmed at **`91.3` (`64/72`) across 3 seeds** on our hard Track B v2 frontier suite (`100%` Tools, `100%` 64K–110K LC, `94.4%` Math), and streams at **`143.0–143.2 tok/s`** (`844–856 tok/s` prefill on `llama.cpp b12843`; `130.1 / 825` on `b12600`) on M5 Max — passing a 20-minute endurance soak with `0.0 MiB` swap-out.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`143.2 tok/s` on M5 Max `b12843`; ~65–72 tok/s on M4 Pro 24 GB; ~28–35 tok/s on M2–M4 Air 24 GB) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟡 Moderate on 24 GB (switch to `-ctk q8_0 -ctv q8_0` or `-c 131072` if running heavy apps); 🟢 Plenty on 32 GB+ |
| **Download Size** | `~10.9 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Works identically on **M1–M5** Macs! On 16 GB Macs, use [`recipes/16gb/groot-19b-a3b/`](../../16gb/groot-19b-a3b/README.md) (`Q4_0` + `q4_0` KV). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600 / b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download GrootTeam/Groot-19B-A3B-261023-GGUF \
  Groot-19B-A3B-261023-Q4_K_M.gguf \
  --revision 2fa1ec958e3bbf7312cf0af97802ff26bfdc5260 \
  --local-dir ~/models/groot-19b-q4km
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari or Chrome to chat immediately — no extra apps needed! (Or connect Cursor / Claude Code / Open WebUI to `http://127.0.0.1:8080/v1`.)

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, 524.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed (`b12843`)** | **`143.2 tok/s`** (`143.0–143.2` across 2 passes; `b12600`: `130.1 tok/s`) |
| **Prefill Speed (`b12843`)** | **`856 tok/s`** (`844–856` across 2 passes; `b12600`: `825 tok/s`) |
| **Intelligence (Track B v2 Frontier (24 tasks, 3-seed AST))** | **`91.3`** (`64/72 (86.5 / 93.8 / 93.8)`) — 70.8% Coding, 94.4% Math, 100% Tools, 100% 64K–110K LC; 132.2 short / 78.4 LC tok/s. |
| **Endurance Stability** | 20-min endurance soak passed (`0.0 MiB` swap-out) |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `-ctk f16 -ctv f16 -b 4096 -ub 2048 --poll 0`: maximizes Metal decode (`+43.9%` over upstream M5 Max baseline `90.4 tok/s`).
- On 24 GB Macs with tight multitasking, set `-ctk q8_0 -ctv q8_0` to save ~2 GiB with negligible speed impact.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `GrootTeam/Groot-19B-A3B-261023-GGUF` | `2fa1ec958e3bbf7312cf0af97802ff26bfdc5260` | `Groot-19B-A3B-261023-Q4_K_M.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
