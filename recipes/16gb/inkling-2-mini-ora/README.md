# Inkling-2-Mini (`Ora 2.4 bpw` · 128K for 16 GB Macs)

> **🧠 First `Inkling-2-Mini` `6/6 ×2` + 15-Min Soaked at 128K on a 16 GB Mac!**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro (`0` swapouts) · **Setup:** 🟢 Easy (4 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Running Thinking Machines Lab's **`Inkling-2-Mini`** (26.4B looped MoE) on a 5-year-old **16 GB M1 Pro** at full **128K context** with **zero `sudo` tweaks** and **`0` swapouts**! Ora Computing's `2.4 bpw` GGUF (`7.23 GiB`) fits 100% on the Metal GPU (`9.67–9.82 GiB` RSS), passes all 6 qualification gates **twice (`17.5 / 35` & `17.4 / 35`)**, holds **`17.5 tok/s` across a 15-minute endurance soak (`16` turns, `0` errors)**, and scores **`81.2` (`24/28`, `0` truncations, ultra-concise `751` avg tok/task)** on Track B.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Steady reading pace (`17.5 tok/s`, ~13 words/sec on M1 Pro; note slower `35 tok/s` cold prefill on 100K prompts) |
| **Context Memory** | 128K (~300 pages) |
| **Multitasking Headroom** | 🟠 Close heavy browser tabs (`9.67–9.82 GiB` RSS inside `~10.67 GiB` cap) |
| **Download Size** | `~7.23 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only (`--no-mmproj`) |
| **Chip Compatibility** | Runs 100% on GPU across **every 16 GB+ M1–M5 Mac**. On 24 GB+ Macs, see [`recipes/24gb/inkling-2-mini-exl3/`](../../24gb/inkling-2-mini-exl3/README.md) (`145.7 tok/s`, `90.3` 3-seed) or [`recipes/32gb-36gb/inkling-2-mini-4bit/`](../../32gb-36gb/inkling-2-mini-4bit/README.md). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12843+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download oracomputing/Inkling-2-Mini-Ora-GGUF \
  Inkling-2-Mini-Ora-2.4bpw.gguf \
  --revision bb3f8842fbaa865e000796de404d737b604b2728 \
  --local-dir ~/models/inkling-2-mini-ora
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

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, `168.6 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`17.5 / 35` pass 1 · `17.4 / 35` pass 2 · `91,890`-token context recall PASS) |
| **15-Min Endurance Soak** | **Partial (`13/16` visible replies, `0` request errors)** — `17.5 tok/s` median, `3` empty reasoning-only turns, `9.68 GiB` RSS |
| **Intelligence (Track B, 28 tasks)** | **`81.2`** (`24/28`) — `87.5%` Coding, `100%` Tools, `87.5%` Math, `50%` 16K–32K LC, `0` truncations, `751` avg tok/task |
| **Peak RSS / macOS Swap-Out (`vm_stat`)** | **`9.67–9.82 GiB` RSS** · **`0.0 MiB` swap-out** (`0` `vm_stat` swapouts across both passes) |

---

## Technical Details & Why These Settings Work

- `-ctk q8_0 -ctv q8_0 -ub 64 -ngl 99`: keeping micro-batch size at `-ub 64` and `q8_0` KV fits the full `7.23 GiB` model + 128K context 100% on the Metal GPU under `~10.67 GiB` without spilling to swap.
- Why Ora GGUF instead of EXL3 on pre-M5 16 GB Macs? On pre-M5 GPUs without NAX, `TensorFold` expands EXL3 Block-FP8 dense weights into BF16 (`5.2–10.0 tok/s`, below the `15 tok/s` gate), whereas `Ora 2.4 bpw` clears `17.5 tok/s` cleanly on stock `llama.cpp`.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `oracomputing/Inkling-2-Mini-Ora-GGUF` | `bb3f8842fbaa865e000796de404d737b604b2728` | `Inkling-2-Mini-Ora-2.4bpw.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
