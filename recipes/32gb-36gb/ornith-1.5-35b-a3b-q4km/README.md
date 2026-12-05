# Ornith-1.5-35B-A3B (`Q4_K_M` + `draft-mtp` · 256K)

> **🥇 #1 Global Speed for Ornith-35B (`145.9` `b12843` / `141.3` `b12600` Lab · `161.4` short)**  
> **Minimum Mac Memory:** `32GB-36GB` · **Verification:** Measured on 128 GB M5 Max · Fits 32–36 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Our **#1 global speed champion for `Ornith-1.5-35B-A3B`** — streams at **`145.9 tok/s` Lab / `763 tok/s` prefill** on `llama.cpp b12843` (`141.3 / 761` on `b12600`, `161.4 tok/s` short, `98.9 @ 64K`, `74.6 @ 116K`), passed **2× 15-minute endurance soaks** with `0.0 MiB` swap-out, and scored **`86.5` (`20/24`, `100%` Tools, `100%` 64K–110K LC, `14.7 s` median task time)** with `RB=3072`.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`145.9 tok/s` `b12843` / `141.3–161.4 tok/s` on M5 Max; ~75–85 tok/s on M4 Pro 36–48 GB) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟠 Tight at 256K `f16` KV on 32 GB (use `-ctk q8_0 -ctv q8_0` or `-c 131072` on 32 GB); 🟢 Plenty on 36 GB–64 GB+ |
| **Download Size** | `~20.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs across **M1–M5**. Note: on lower-bandwidth Macs (`<= 200 GB/s`), verify whether `--spec-type draft-mtp` helps vs omitting it; on M3/M4/M5 Max (`300–546 GB/s`), `draft-mtp` gives a massive `+19.5%` boost at 64K–116K! |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600 / b12843`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download ornith-ai/Ornith-1.5-35B-A3B-GGUF \
  Q4_K_M/Ornith-1.5-35B-Q4_K_M.gguf \
  --revision 12393612fd4f730ff5aadc23e9b8f9648aa49ceb \
  --local-dir ~/models/ornith-1.5-35b-q4km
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
| **Decode Speed (`b12843`)** | **`145.9 tok/s`** (`b12600`: `141.3 tok/s`) |
| **Prefill Speed (`b12843`)** | **`763 tok/s`** (`b12600`: `761 tok/s`) |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`86.5`** (`20/24`) — RB=3072: 62.5% Coding, 83.3% Math, 100% Tools, 100% 64K-110K LC, 0 truncs, 14.7s median task time. |
| **Long-Context Decode (64K / 116K)** | **`98.9 tok/s`** @ 64K · **`74.6 tok/s`** @ 116K |
| **Endurance Stability** | 2× 15-min soaks passed (`0.0 MiB` swap-out) |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--spec-type draft-mtp --spec-draft-n-max 1 --poll 0`: jumped decode from `126.5 → 141.3 tok/s` Lab and `+19.5%` at 64K–116K (`80.3 → 98.9` @64K)!
- `-b 4096 -ub 2048`: optimal balance (doubling `-ub` to `4096` did not improve prefill).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `ornith-ai/Ornith-1.5-35B-A3B-GGUF` | `12393612fd4f730ff5aadc23e9b8f9648aa49ceb` | `Q4_K_M/Ornith-1.5-35B-Q4_K_M.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
