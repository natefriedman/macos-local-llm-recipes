# Welp-35B-A3B (`GGUF` · 256K)

> **🧩 Fast 12 GiB 35B MoE**  
> **Minimum Mac Memory:** `24GB` · **Verification:** Measured on 128 GB M5 Max · Fits 24 GB+ Macs · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

A compact `12 GiB` 35B MoE that qualified `6/6 ×2` at **`128.3 tok/s`** decode / **`849 tok/s`** prefill on `llama.cpp b12843` (`118.4 / 832` on `b12600`), passed a 15-minute endurance soak with `0.0 MiB` swap-out, and scored **`78.1` (`18/24`, `100%` 64K–110K LC, `0` truncs)** on Track B v2 with `RB=3072`. Prefer [`Groot-19B-A3B`](../groot-19b-a3b-q4km/README.md) (`91.3`) or [`Ornith-1.5-35B`](../../32gb-36gb/ornith-1.5-35b-a3b-q4km/README.md) (`86.5`) for tougher coding/math.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant streaming (`128.3 tok/s` on M5 Max `b12843`; `118.4 tok/s` on `b12600`) |
| **Context Memory** | 256K (~600 pages) |
| **Multitasking Headroom** | 🟠 Tight at 256K `f16` KV on 24 GB (use `q8_0` KV on 24 GB); 🟢 Plenty on 32 GB+ |
| **Download Size** | `~12.0 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs identically on **M1–M5** Macs. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download quaedra/Welp-35B-A3B-GGUF \
  Welp-35B-A3B.gguf \
  --revision 3e4a3adbda8df07d2889978170d9955c2e59fb7a \
  --local-dir ~/models/welp-35b-a3b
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
| **Decode Speed (`b12843`)** | **`128.3 tok/s`** (`b12600`: `118.4 tok/s`) |
| **Prefill Speed (`b12843`)** | **`849 tok/s`** (`b12600`: `832 tok/s`) |
| **Intelligence (Track B v2 Frontier (24 tasks))** | **`78.1`** (`18/24`) — RB=3072: 62.5% Coding, 66.7% Math, 83.3% Tools, 100% 64K-110K LC, 0 truncations. |
| **Endurance Stability** | 15-min soak passed (`0.0 MiB` swap-out) |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `-b 4096 -ub 2048 --poll 0`: lifted M5 Max decode `+15.7%` (`102.3 → 118.4 tok/s`).
- `--reasoning-budget 3072`: keeps responses crisp with `0` truncations.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `quaedra/Welp-35B-A3B-GGUF` | `3e4a3adbda8df07d2889978170d9955c2e59fb7a` | `Welp-35B-A3B.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
