# 24 GB Mac Recipes (Apple Silicon M2–M5)

**Default macOS Metal GPU Budget:** `~16–18 GiB` (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Provenance Note:** Recipes in this folder were **physically measured on a 128 GB Apple M5 Max** (`524.6 GB/s` bandwidth) and sized strictly inside a 24 GB Mac's `~16–18 GiB` default Metal GPU budget (`9.4–12.0 GiB` weights + KV). **You can also run every recipe in [`16gb/`](../16gb/README.md) with generous multitasking headroom!**

> **Have a 24 GB Mac (M2/M3/M4/M5 Air, Pro, or Mac mini)?** Run `macos-llm-bench` on these configs and submit your real-world measurements via [`CONTRIBUTING.md`](../../CONTRIBUTING.md)!

---

## Pick Your 24 GB Model in 30 Seconds

| If You Want... | Pick This Recipe | Setup | M5 Max Measured Speed | Frontier Intelligence (Track B v2) | Chip Note |
| :--- | :--- | :---: | :--- | :---: | :--- |
| 🏆 **Best Easy 256K Daily Driver** *(start here!)* | **[Groot-19B-A3B (`Q4_K_M`, 256K)](groot-19b-a3b-q4km/README.md)** | 🟢 Easy (`llama.cpp`) | **`143.2 tok/s`** dec / `856` pref (`b12843`) | **`91.3`** (3-seed, `64/72`) | Works identically on **M1–M5**! |
| ⚡ **Fastest High-Intelligence (`9.4 GiB` + Vision)** | **[Inkling-2-Mini EXL3 (`2.49 bpw + DFlash2`)](inkling-2-mini-exl3/README.md)** | 🔴 Advanced (`TensorFold`) | **`145.7`** Lab / **`180.3`** TB=3072 | **`90.3`** (3-seed, `63/72`) · **`25/30` Cortheon AIME!** | Best on **M5** (NAX); on M2–M4 still fits 24 GB (+2.1 GiB BF16 dense, lower tok/s) |
| 🧩 **Alternative 35B MoE at 256K** | **[Welp-35B-A3B (`GGUF`, 256K)](welp-35b-a3b/README.md)** | 🟢 Easy (`llama.cpp`) | **`128.3 tok/s`** dec / `849` pref (`b12843`) | `78.1` (`18/24`, `RB=3072`) | Works identically on **M1–M5**! |

---

## What Performance to Expect on Your 24 GB Mac

Since these numbers were measured on a `524.6 GB/s` M5 Max, scale decode speed roughly by your chip's memory bandwidth (see [`guides/understanding-performance.md`](../../guides/understanding-performance.md)):
- **24 GB M4 Pro (`273 GB/s`):** Expect **~50–55%** of M5 Max decode (~`65–72 tok/s` on `Groot-19B Q4_K_M` — still instant streaming!).
- **24 GB M5 Base (`153 GB/s` + NAX):** Expect **~30%** of M5 Max decode (~`38–42 tok/s` on `Groot-19B`, ~`45–55 tok/s` on `Inkling-2-Mini EXL3` with M5 NAX!).
- **24 GB M2/M3/M4 Air (`100–120 GB/s`):** Expect **~20–25%** of M5 Max decode (~`26–33 tok/s` on `Groot-19B` — faster than you can read!).
- **KV cache tip on 24 GB:** At 256K context with `f16` KV cache, `Groot-19B Q4_K_M` fits comfortably; if you keep heavy browser tabs open, switch `-ctk f16 -ctv f16` to `-ctk q8_0 -ctv q8_0` (or `-c 131072`) to reclaim ~2–3 GiB instantly.

---

## Complete 24 GB Roster (All 3 Passed 6/6 ×2 Qualification on M5 Max)

| Recipe | Engine | Quant | Context | Download Size | Measured On | Lab Decode / Prefill | Track B v2 (24 tasks) |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: | :---: |
| **[inkling-2-mini-exl3](inkling-2-mini-exl3/README.md)** ★ | `TensorFold 1.3.7` | `2.49 bpw` EXL3 + `DFlash2` | `256K` | `9.4 GiB` | M5 Max 128 GB | **`145.7`** / `1,864` (`180.3` short) | **`90.3`** 3-seed (`90.6` seed-42) |
| **[groot-19b-a3b-q4km](groot-19b-a3b-q4km/README.md)** ★ | `llama.cpp b12843` | `Q4_K_M` (`f16` KV) | `256K` | `10.9 GiB` | M5 Max 128 GB | **`143.2`** / `856` (`+10.1%` vs `b12600`) | **`91.3`** 3-seed (`64/72`) |
| **[welp-35b-a3b](welp-35b-a3b/README.md)** | `llama.cpp b12843` | `GGUF` (`f16` KV) | `256K` | `12.0 GiB` | M5 Max 128 GB | **`128.3`** / `849` (`+8.4%` vs `b12600`) | `78.1` (`18/24`, `RB=3072`) |
