# Qwen4-35B-A3B (`UD-IQ1_S` + SSD-Lazy PLE + `RB=2048` · 128K)

> **🔥 First Verified `Qwen4-35B-A3B` at Full 128K on a 16 GB Mac (`32.0 tok/s` · `88.6` 3-Seed Track B · `17/17` Clean Soak · `0.0 MiB` Swap-Out)**  
> **Minimum Mac Memory:** `16 GB` (`10.14–10.29 GiB` peak RSS) · **Verification:** Physically measured on 16 GB Apple M1 Pro · **Setup:** 🟢 Easy (5 min · `llama.cpp b13007+`)

---

## Plain-English Summary

Running **Alibaba's 35B `Qwen4-35B-A3B`** on a **16 GB Mac** with **zero `sudo` tweaks** and **`0.0 MiB` swap-out** is possible because of how `llama.cpp b13007+` handles Qwen4's **Per-Layer Embeddings (PLE)**: the `~19.8 GiB` `UD-IQ1_S` GGUF sits on the internal SSD, while `-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on` keeps only the active model weights and `q4_0` 128K KV cache resident in memory (`10.14–10.29 GiB` RSS).

On our 16 GB M1 Pro (`168.6 GB/s`), this configuration passed **6/6 qualification `2/2` at 128K** (`31.9–32.0 tok/s` decode / `269–271 tok/s` prefill, `0.0 MiB` swap-out), scored **`88.6` (`73/84`, `0` truncations, `100%` Tools, `100%` Long Context)** across a **3-seed 84-task Track B** run with `--reasoning-budget 2048`, and passed a **15-minute soak with `17/17` (`100%`) valid visible replies** at `31.3 tok/s` (`0.0 MiB` swap-out).

> **Why `--reasoning-budget 2048` is baked into `launch.sh`:** Uncapped runs passed `2/2` 6/6 qualification (`32.0 / 271` and `31.9 / 269`) but failed the 15-minute soak visible-answer gate (`12/15`, `3` empty visible turns). Adding `--reasoning-budget 2048` eliminated every empty turn (`17/17` valid visible) with `0` truncations across 84 Track B tasks.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`31.9–32.0 tok/s` Lab, `31.3 tok/s` sustained 15m soak on M1 Pro; ~20 tok/s on M2/M3 Air; ~45+ tok/s on M4 Pro) |
| **Context Memory** | `128K` (~300 pages, `q4_0` KV cache) |
| **Multitasking Headroom** | 🟠 Close heavy browser tabs (`10.14–10.29 GiB` RSS; start with clean OS memory / low swap) |
| **Download Size** | `~19.8 GiB` on internal SSD *(keep ≥ 25 GiB extra SSD free; lazy mmap keeps RAM at ~10.2 GiB)* |
| **Vision (Images)** | ❌ Text / Code / Tools only (`--no-mmproj`) |
| **Chip Compatibility** | Works across **16 GB M1–M5 Macs** (`llama.cpp b13007+`). Do **not** enable native MTP on 16 GB (`mtp1`/`mtp2` triggered `182–287 MiB` swap-out aborts). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp b13007+`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b13007` or newer** (required for `--load-mode mmap --lazy-mode on` Qwen4 PLE support).

### 2. Download the Exact Pinned Weights (to `~/models/` on Internal SSD — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download unsloth/Qwen4-35B-A3B-GGUF \
  UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf \
  UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf \
  --revision 85a51187d937d87d799be9a10fa30732ee31432c \
  --local-dir ~/models/qwen4-35b-a3b-ud-iq1s
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari or Chrome to chat immediately — or connect Cursor, Claude Code, Cline, or Open WebUI to `http://127.0.0.1:8080/v1` (model ID: `Qwen4-35B-A3B`).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, `168.6 GB/s` measured, macOS `27.2.1`, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (128K, uncapped, `n=2`)** | **`6/6 ×2`** — Pass 1: **`32.0 tok/s`** dec / **`271`** pref (`10.27 GiB` RSS) · Pass 2: **`31.9 tok/s`** dec / **`269`** pref (`10.29 GiB` RSS) · median **`32.0 / 270`** · **`0.0 MiB` swap-out** |
| **15-Min Endurance Soak (`RB=2048`)** | **PASSED (`17/17` valid visible turns = `100%`)** · `31.3 tok/s` median · `0` request errors · `0` empty turns · `10.14 GiB` RSS · **`0.0 MiB` swap-out** *(uncapped soak failed visible-answer gate at `12/15`, `3` empty turns)* |
| **3-Seed Track B (`84` tasks, `RB=2048`)** | **`88.6`** (**`73/84`**, `0` truncations, `543.8` avg tok/task) — Coding `66.7%`, Tools **`100.0%`**, Math `87.5%`, Long Context **`100.0%`** · **`0.0 MiB` swap-out** |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** across qualification, 3-seed Track B, and `RB=2048` 15m soak *(requires clean low-swap OS headroom before launch)* |

---

## Technical Details & Why These Settings Work

- `-ot per_layer_token_embd=CPU --load-mode mmap --lazy-mode on`: keeps Qwen4's large Per-Layer Embeddings lazily memory-mapped on disk instead of pinning them into unified RAM, bringing a `19.8 GiB` model down to `~10.2 GiB` RSS with zero swap-outs.
- `-ctk q4_0 -ctv q4_0 -fa on -fit off`: fits full `128K` context inside the 16 GB default Metal cap (`~10.67 GiB`).
- `--reasoning-budget 2048`: prevents empty-answer thinking burnouts (`12/15 → 17/17` visible soak replies) while holding `88.6` (`73/84`) across 3 seeds.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `unsloth/Qwen4-35B-A3B-GGUF` | `85a51187d937d87d799be9a10fa30732ee31432c` | `UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf`, `00002-of-00002.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
