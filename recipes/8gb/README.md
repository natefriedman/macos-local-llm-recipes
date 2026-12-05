# 8 GB Mac Recipes (Apple Silicon M1–M4)

**Default macOS Metal GPU Budget:** `~5.33 GiB` (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Physically Measured On:** Fanless Apple M2 MacBook Air 8 GB (`Mac14,15`, 10-core GPU, `91.0 GB/s` measured bandwidth, `3.36 TFLOP/s` FP16 GEMM, macOS 15.8.3)  
**Compatible With:** Every 8 GB Apple Silicon Mac — M1 / M2 / M3 MacBook Air, MacBook Pro, Mac mini, and iMac.

> **Yes, an 8 GB fanless MacBook Air can run genuinely useful local AI** — without `sudo` and with zero kernel hacks. All **5 recipes** below passed **all 6 qualification gates twice (`6/6 ×2`, merged in [`sybil-solutions/local-ai-registry #637`](https://github.com/sybil-solutions/local-ai-registry/pull/637))**, completed **15-minute fanless runs with `0` HTTP/stream errors** (with exact valid visible-answer counts and `vm_stat` swap-out bytes reported below), and were graded on our deterministic 28-task Track B suite.

---

## Pick Your 8 GB Model in 30 Seconds

| If You Want... | Pick This Recipe | Setup | Typing Feel (Fanless M2 Air) | Multitasking Headroom | Intelligence (Track B) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| 🏆 **#1 8 GB Daily Driver** *(start here!)* | **[LFM3-1.7B (`QAD-Q4_0` · `128K`)](lfm3-1.7b/README.md)** | 🟢 Easy (`llama.cpp`) | **Instant streaming** (`69.2 tok/s`, ~52 words/s) | 🟢 ~6 GB free (`2.08 GiB` RSS) | **`87.5`** (`24/28`, `0` truncs!) |
| 🧠 **Full 9B Reasoning Model in 3.3 GiB** | **[Ternary-Bonsai-2-9B (`Q2_0` · `64K`)](bonsai-2-9b/README.md)** | 🟢 Easy (`llama.cpp`) | **Steady reading pace** (`17.2 tok/s`, ~13 words/s) | 🟡 Chrome OK (`3.34 GiB` RSS) | **`78.1`** (`22/28`, `0` truncs!) |
| ⚡ **Fastest 8 GB Speed (8B MoE / 1B Active)** | **[LFM2.5-8B-A1B (`Q4_0` · `32K`)](lfm2.5-8b-a1b/README.md)** | 🟢 Easy (`llama.cpp`) | **Instant streaming** (`73.3 tok/s`, ~55 words/s) | 🟠 Close heavy tabs (`4.64 GiB` RSS) | `68.8` (`20/28`, `100%` Tools) |
| 🎯 **Best 8 GB MLX Agent (`oMLX + TQ4`)** | **[Nemotron-3.5-Bolt-E4B (`oMLX 0.8.4` · `32K`)](nemotron-3.5-bolt-e4b/README.md)** | 🟡 Moderate (`oMLX`) | **Comfortable chat** (`28.6 tok/s`, `21.3` soak) | 🟠 Close heavy tabs (`~4.6 GB`) | **`71.9`** (`21/28`, `100%` Tools/Math) |
| 🪶 **Tiny 125K Text Helper (`<1 GiB` download)** | **[LFM3-VL-2B (`QAD-Q4_0` · `125K` text)](lfm3-vl-2b/README.md)** | 🟢 Easy (`llama.cpp`) | **Instant streaming** (`69.3 tok/s`, `64.9` soak) | 🟢 ~6 GB free (`2.05 GiB` RSS) | `53.1` (`16/28`, `100%` Tools) |

---

## Complete Verified 8 GB Roster (All 5 Passed `6/6 ×2` on Fanless M2 Air)

| Recipe | Engine | Quant | Context | Decode (tok/s) | Prefill (tok/s) | Qual Swap-Out (`vm_stat`) | Download Size | 15m Soak (`0` req err; visible replies) | Track B (28 tasks, `RB=2048`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **[lfm3-1.7b](lfm3-1.7b/README.md)** ★ | `llama.cpp b12843` | `QAD-Q4_0` (`q8_0` KV) | `128K` | **`69.2`** (`67.2` #2) | **`444`** (`414` #2) | **`0.0 MiB`** (`×2`) | `1.05 GiB` | `61.7 tok/s` (`24/53` visible, `0` req err) | **`87.5`** (`24/28`, `100%` Tools/Math/16–32K) |
| **[bonsai-2-9b](bonsai-2-9b/README.md)** ★ | `llama.cpp b12843` | `Ternary Q2_0` (`q4_0` KV) | `64K` | `17.2` (`16.8` #2) | `102` (`102` #2) | **`0.0 MiB`** (`×2`) | `2.56 GiB` | `15.9 tok/s` (`5/12` visible, `0` req err) | **`78.1`** (`22/28`, `100%` Tools/Math) |
| **[nemotron-3.5-bolt-e4b](nemotron-3.5-bolt-e4b/README.md)** | `oMLX 0.8.4` | `MLX 4-bit` (`TQ4` KV) | `32K` | `28.6` (`24.0` #2) | `319` (`253` #2) | `2,105.9–3,187.0 MiB` (`2.06–3.11 GiB`) | `4.11 GiB` | `21.3 tok/s` (`21/25` visible, `0` req err) | **`71.9`** (`21/28`, `100%` Tools/Math) |
| **[lfm2.5-8b-a1b](lfm2.5-8b-a1b/README.md)** ★ | `llama.cpp b12843` | `Q4_0` (`q4_0` KV) | `32K` | **`73.3`** (`71.7` #2) | `439` (`432` #2) | `0.0–257.9 MiB` | `4.51 GiB` | **`67.3 tok/s`** (`46/57` visible, `0` req err) | `68.8` (`20/28`, `100%` Tools) |
| **[lfm3-vl-2b](lfm3-vl-2b/README.md)** | `llama.cpp b12843` | `QAD-Q4_0` (`q8_0` KV, text) | `125K` | `69.3` (`69.2` #2) | `388` (`430` #2) | `0.0–39.1 MiB` | `0.98 GiB` | `64.9 tok/s` (**`0/51` visible** — empty-turn caveat) | `53.1` (`16/28`, `100%` Tools) |

*(Looking for `Granite-4.2-3B` on 8 GB or our `Ornith-1.5-9B` 8 GB OOM boundary? See [`recipes/experimental/README.md`](../experimental/README.md).)*

---

## Three Golden Rules for 8 GB Macs

1. **Respect the `~5.33 GiB` Metal GPU wired limit:** Even if a model file is ~4 GiB, uncompressed `f16` KV at 64K will trigger `kIOGPUCommandBufferCallbackErrorOutOfMemory` during prefill (`Nemotron-3.5-Bolt-E4B` failed at `64K f16` and passed cleanly at `32K + TQ4` KV; `Ornith-1.5-9B` MLX 4-bit at `4.93 GB` OOM'd at `32K`). Use `q8_0` KV on tiny `≤2B` models (`LFM3-1.7B`, `LFM3-VL-2B`) and `q4_0` / `TQ4` KV + `-ub 128` on 4–9B models.
2. **Expect ~10–16% thermal settle on fanless Airs during long sessions:** On a fanless M2 Air, `LFM3-1.7B` settled cleanly from `69.2 → 61.7 tok/s` over 15 minutes (`53` turns, `0` errors), `LFM2.5-8B-A1B` held `67.3 tok/s` (`57` turns), and `Bolt-E4B` settled `28.6 → 21.3 tok/s` — all comfortably above reading speed.
3. **Keep a `2,048`-token reasoning budget (`--reasoning-budget 2048`):** Our 8 GB daily drivers scored `0` truncations and `100%` Tools/Math under `RB=2048`.
