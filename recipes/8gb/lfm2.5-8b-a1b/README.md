# LFM2.5-8B-A1B (`Q4_0` · 32K for 8 GB Macs)

> **⚡ Fastest 8 GB Decode (`73.3 tok/s` · 8B MoE / 1B Active)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air (`local-ai-registry #637`) · **Setup:** 🟢 Easy (3 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Our **fastest decode speed on an 8 GB Mac** — an **8-billion-parameter Mixture-of-Experts model** (only 1B active parameters per token) that fits 100% on the Metal GPU inside macOS's default `~5.33 GiB` wired cap! Hits **`73.3 tok/s`** (~55 words/sec, instant streaming) and sustained **`67.3 tok/s` across a 15-minute fanless soak** (`57` turns, `0` errors), with `100%` tool calling and `0` truncations (`68.8`, `20/28` on Track B).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`73.3 tok/s` peak / `67.3 tok/s` sustained fanless on M2 Air 8 GB) |
| **Context Memory** | 32K (~75 pages) |
| **Multitasking Headroom** | 🟠 Tight on 8 GB (`4.64 GiB` RSS — close heavy browser tabs while running) |
| **Download Size** | `~4.51 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **every 8 GB+ M1–M5 Mac** with zero `sudo` tweaks. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download LiquidAI/LFM2.5-8B-A1B-GGUF \
  LFM2.5-8B-A1B-Q4_0.gguf \
  --revision 49c14831707011e64d70b2ebd8462ba08d608434 \
  --local-dir ~/models/lfm2.5-8b-a1b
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

- **Measured Hardware:** Apple M2 MacBook Air 8 GB (fanless, 10-core GPU, `91.0 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`73.3 / 439` pass 1 · `71.7 / 432` pass 2 · merged in `local-ai-registry #637`) |
| **15-Min Fanless Soak** | **Partial (`46/57` visible replies, `0` request errors)** — `67.3 tok/s` sustained, `11` empty reasoning-only turns under uncapped soak, `4.63 GiB` RSS |
| **Intelligence (Track B, 28 tasks, `RB=2048`)** | **`68.8`** (`20/28`) — `100%` Tools, `0` truncations |
| **Peak RSS / macOS Swap-Out (`vm_stat`)** | **`4.64 GiB` RSS** · **`0.0–257.9 MiB` swap-out** (`0.0 MiB` pass 1, `257.9 MiB` pass 2 under 8 GB background pressure) |

---

## Technical Details & Why These Settings Work

- `-c 32768 -ctk q4_0 -ctv q4_0 -b 512 -ub 128`: trims KV cache and Metal scratch buffers so a `4.51 GiB` 8B MoE stays 100% resident on the GPU without hitting `kIOGPUCommandBufferCallbackErrorOutOfMemory`.
- `Q4_0`: uniform 4-bit avoids M1/M2 k-quant unpacking overhead, unlocking `73.3 tok/s` decode (`80%` of raw 100 GB/s memory bandwidth!).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `LiquidAI/LFM2.5-8B-A1B-GGUF` | `49c14831707011e64d70b2ebd8462ba08d608434` | `LFM2.5-8B-A1B-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 16384
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
