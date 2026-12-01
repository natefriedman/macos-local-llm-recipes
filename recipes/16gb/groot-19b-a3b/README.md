# Groot-19B-A3B (`Q4_0` · 128K)

> **🏆 #1 Overall 16 GB Daily Driver**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (5 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Your #1 all-around daily driver on a 16 GB Mac. Despite fitting inside macOS's default 10.67 GiB GPU cap with zero `sudo` tweaks, it scored a **perfect 100.0 (`28/28`)** on our real Python coding, math, tool-calling, and 32K long-document suite — while typing faster than you can read (`47.6 tok/s`, ~35 words/sec on M1 Pro). Upgrading *up* from 2-bit/3-bit to uniform 4-bit `Q4_0` actually ran **faster** on M1 Pro (beating the upstream 64 GB M1 Max!).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`47.6 tok/s`, ~35 words/sec on M1 Pro; ~25–30 tok/s on M2/M3 Air; ~65+ tok/s on M4 Pro) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟡 Moderate headroom (~7.3 GiB used — Chrome & VS Code run smoothly alongside it) |
| **Download Size** | `~10.3 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs identically on **M1, M2, M3, M4, and M5** Macs. Uniform `Q4_0` avoids the M1/M2 k-quant ALU bottleneck and gives both higher speed and perfect 28/28 accuracy. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843 (also verified on b12600)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download bartowski/GrootTeam_Groot-19B-A3B-261023-GGUF \
  GrootTeam_Groot-19B-A3B-261023-Q4_0.gguf \
  --revision 0025df0d03fb385344394f4e5afd73ce47da0680 \
  --local-dir ~/models/groot-19b-q4_0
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

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, 168.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`47.6 tok/s`** |
| **Prefill Speed** | **`169 tok/s`** |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`100.0`** (`28/28`) — 100% Coding, 100% Tools, 100% Math, 100% 16K–32K Recall; 0 truncations; 978 avg tok/task. |
| **macOS Swap Growth** | **`0.0 MiB`** |

## Verified Variants

- **Baseline (`b12600`, `-b 512 -ub 128`):** `44.7 tok/s` dec / `157` pref, `6.24 GiB` RSS, `100.0` Track B (useful if you want ~1 GiB extra multitasking headroom).
- **Have 24 GB+ RAM?** See [`recipes/24gb/groot-19b-a3b-q4km/`](../../24gb/groot-19b-a3b-q4km/README.md) for full `Q4_K_M` + `f16` KV at `256K`!

---

## Technical Details & Why These Settings Work

- `Q4_0` instead of `Q2_K`/`Q3_K_M`: eliminates older M1/M2 k-quant shader stalls (`47.6` vs `34.9` Q3_K_M) while lifting accuracy to 28/28.
- `llama.cpp b12843` + `-b 1024 -ub 256`: adds a free `+6.5%` decode & `+7.6%` prefill boost over `b12600` (`44.7 / 157 → 47.6 / 169`) while staying strictly below the `10.67 GiB` Metal wired limit.
- `-ctk q4_0 -ctv q4_0 -fa on`: fits full `128K` context cleanly in 16 GB with zero swap.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `bartowski/GrootTeam_Groot-19B-A3B-261023-GGUF` | `0025df0d03fb385344394f4e5afd73ce47da0680` | `GrootTeam_Groot-19B-A3B-261023-Q4_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
