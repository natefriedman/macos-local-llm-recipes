# 8 GB Mac Recipes (Apple Silicon M1–M4)

**Default macOS Metal GPU Budget:** `~5.33 GiB` (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Physically Measured On:** Fanless Apple M2 MacBook Air 8 GB (`Mac14,15`, 10-core GPU, `91.0 GB/s` measured bandwidth, `3.36 TFLOP/s` FP16 GEMM, macOS 15.8.3)  
**Compatible With:** Every 8 GB Apple Silicon Mac — M1 / M2 / M3 MacBook Air, MacBook Pro, Mac mini, and iMac.

> **Yes, an 8 GB fanless MacBook Air can run genuinely useful local AI** — without `sudo`, without touching swap, and with room left for macOS and Chrome. Every recipe in this folder passed **all 6 qualification gates twice (`6/6 ×2`)**, survived a **15-minute continuous soak (`0` errors)**, and was graded on our deterministic 28-task Track B suite.

---

## Pick Your 8 GB Model in 30 Seconds

| If You Want... | Pick This Recipe | Setup | Typing Feel (Fanless M2 Air) | Multitasking Headroom | Intelligence (Track B) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| 🏆 **#1 8 GB Daily Driver** *(start here!)* | **[LFM3-1.7B (`QAD-Q4_0` · `128K`)](lfm3-1.7b/README.md)** | 🟢 Easy (`llama.cpp`) | **Instant streaming** (`69.2 tok/s`, ~52 words/s) | 🟢 ~6 GB free (`2.08 GiB` RSS) | **`87.5`** (`24/28`, `0` truncs!) |
| 🧠 **Full 9B Reasoning Model in 3.3 GiB** | **[Ternary-Bonsai-2-9B (`Q2_0` · `64K`)](bonsai-2-9b/README.md)** | 🟢 Easy (`llama.cpp`) | **Steady reading pace** (`17.2 tok/s`, ~13 words/s) | 🟡 Chrome OK (`3.34 GiB` RSS) | **`78.1`** (`22/28`, `0` truncs!) |

---

## Complete Verified 8 GB Roster (`6/6 ×2` + 15-Min Soaked on Fanless M2 Air)

| Recipe | Engine | Quant | Context | Decode (tok/s) | Prefill (tok/s) | Peak RSS | Download Size | 15m Soak | Track B (28 tasks, `RB=2048`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **[lfm3-1.7b](lfm3-1.7b/README.md)** ★ | `llama.cpp b12843` | `QAD-Q4_0` (`q8_0` KV) | `128K` | **`69.2`** (`67.2` #2) | `444` (`414` #2) | `2.08 GiB` | `1.05 GiB` | `61.7 tok/s` (`53t`, `0` err) | **`87.5`** (`24/28`, `100%` Tools/Math/16–32K) |
| **[bonsai-2-9b](bonsai-2-9b/README.md)** ★ | `llama.cpp b12843` | `Ternary Q2_0` (`q4_0` KV) | `64K` | **`17.2`** (`16.8` #2) | `102` (`102` #2) | `3.34 GiB` | `2.56 GiB` | `15.9 tok/s` (`12t`, `0` err) | **`78.1`** (`22/28`, `100%` Tools/Math) |

---

## Three Golden Rules for 8 GB Macs

1. **Respect the `~5.33 GiB` Metal GPU wired limit:** Even if a model file is under 4 GiB, uncompressed `f16` KV at 64K will trigger `kIOGPUCommandBufferCallbackErrorOutOfMemory` during prefill. Use `q8_0` KV on tiny `≤2B` models (`LFM3-1.7B`) and `q4_0` KV + `-ub 128` on 9B models (`Bonsai-2-9B`).
2. **Expect ~10% thermal settle on fanless Airs during long sessions:** On a fanless M2 Air, `LFM3-1.7B` settled cleanly from `69.2 → 61.7 tok/s` over 15 minutes of continuous load (53 turns, 0 errors), and `Bonsai-2-9B` settled from `17.2 → 15.9 tok/s` — both comfortably above reading speed.
3. **Keep a `2,048`-token reasoning budget (`--reasoning-budget 2048`):** Both 8 GB champions scored `0` truncations and `100%` Tools/Math under `RB=2048`.
