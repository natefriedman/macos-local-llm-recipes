# 16 GB Mac Recipes (Apple Silicon M1–M5)

**Default macOS Metal GPU Budget:** `~10.67 GiB` (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Physically Measured On:** Apple M1 Pro 16 GB (16-core GPU, `168.6 GB/s` measured bandwidth, `4.78 TFLOP/s` FP16 GEMM, macOS 27.2.1)  
**Compatible With:** Every 16 GB Apple Silicon Mac — MacBook Air, MacBook Pro, Mac mini, and iMac (M1, M2, M3, M4, M5).

> **The big surprise:** You do **not** need a $4,000 Mac Studio to run genuinely smart local AI. Even a 5-year-old **16 GB M1 Pro** runs **19B–35B MoE models at full 128K context** (~300 pages of memory) faster than you can read — with **`0.0 MiB` swap-out** on clean runs and **`28/28` (`100.0`)** on our coding, math, tool-calling, and long-document benchmark. *(Swap-out audit `2026-12-05`: individual `recipe.json` files now report cumulative `vm_stat` swap-out bytes alongside peak RSS — several tight 16 GB models swapped out `75.9 MiB` to `3.17 GiB` on heavier passes while `LFM2.5-24B`, `Inkling-2-Mini-Ora`, `Gemma 4 12B`, `Ornith-1.5-9B`, and `Bolt-E4B` stayed at `0.0 MiB`.)*

---

## Pick Your 16 GB Model in 30 Seconds

| If You Want... | Pick This Recipe | Setup | Typing Feel (M1 Pro) | Multitasking Headroom | Intelligence (Track B) |
| :--- | :--- | :---: | :--- | :---: | :---: |
| 🏆 **Best All-Around Daily Driver** *(start here!)* | **[Groot-19B-A3B (`Q4_0`)](groot-19b-a3b/README.md)** | 🟢 Easy (`llama.cpp`) | **Faster than reading** (`47.6 tok/s`, ~35 words/s) | 🟡 Chrome + VS Code OK (`7.3 GiB`) | **`100.0`** (`28/28`) |
| ⚡ **Snappiest Coding & Chat Agent** | **[LFM2.5-24B-A2B (`QAD-Q2_K_L`)](lfm2.5-24b-a2b/README.md)** | 🟢 Easy (`llama.cpp`) | **Instant streaming** (`62.1 tok/s`, ~46 words/s) | 🟡–🟠 Close heavy tabs (`4.8–10.4 GiB`) | **`90.6`** (`25/28`) |
| 📷 **Instant Tiny Helper & Vision (Images)** | **[LFM3-VL-2B (`QAD-Q4_0`)](lfm3-vl-2b/README.md)** | 🟢 Easy (`llama.cpp`) | **Blink-and-it's-done** (`110.2 tok/s`, ~82 words/s) | 🟢 Plenty of room (`3.1 GiB`) | `50.0` (100% Tools + Vision) |
| 🧠 **Highest-Accuracy Gemma / 26B MoE** | **[Gemma 4 26B-A4B (`IQ3_S` / `IQ2_M`)](gemma-4-26b-a4b/README.md)** | 🟢 Easy (`llama.cpp`) | **Steady reading pace** (`24.5–28.6 tok/s`, ~18–21 words/s) | 🟠 Close heavy tabs (`10.1–11.1 GiB`) | **`96.9`** (`27/28`) |
| 🪶 **Low-RAM Qwen 9B (with Thinking Budget)** | **[Qwen3.5-9B (`oMLX 4-bit`)](qwen3.5-9b/README.md)** | 🟡 Moderate (`oMLX`) | **Faster than reading** (`33.9 tok/s`, ~25 words/s) | 🟢 Plenty of room (`5.4 GiB`) | **`87.5`** (`24/28`, `TB=2048`) |
| 🔥 **128K `Qwen4-35B-A3B` on 16 GB (`0.0 MiB` Swap)** | **[Qwen4-35B-A3B (`UD-IQ1_S` + Lazy PLE)](qwen4-35b-a3b/README.md)** | 🟢 Easy (`llama.cpp b13007+`) | **Faster than reading** (`32.0 tok/s`, `17/17` soak) | 🟠 Close heavy tabs (`10.2 GiB` RSS, `19.8 GiB` SSD) | **`88.6`** (3-seed `73/84`, `RB=2048`) |
| 🔥 **35B MoE 100% on GPU** | **[Ornith-1.5-35B-A3B (`IQ2_XXS`)](ornith-1.5-35b-a3b/README.md)** | 🟢 Easy (`llama.cpp`) | **Faster than reading** (`41.2 tok/s`, ~31 words/s) | 🟡 Chrome + VS Code OK (`6.9 GiB`) | **`84.4`** (`23/28`, `RB=2048`) |
| 🎯 **Compact Coding/Math Ace (`2×64K` / `128K`)** | **[Nemotron-3.5-Bolt-E4B (`Q4_0`)](nemotron-3.5-bolt-e4b/README.md)** · **[`oMLX` 128K](nemotron-3.5-bolt-e4b-omlx/README.md)** | 🟢 Easy / 🟡 `oMLX` | **Faster than reading** (`44.4–46.7 tok/s`) | 🟢–🟡 `4.86–6.64 GiB` RSS | **`90.6`** (`llama`) / `84.4` (`oMLX`) |
| 🧩 **128K `Inkling-2-Mini` on 16 GB** | **[Inkling-2-Mini (`Ora 2.4 bpw` · 128K)](inkling-2-mini-ora/README.md)** | 🟢 Easy (`llama.cpp`) | **Steady reading pace** (`17.5 tok/s`, 15m soaked) | 🟠 Close heavy tabs (`9.8 GiB`) | **`81.2`** (`24/28`, `0` truncs!) |

---

## What Performance Can You Expect on *Your* Exact 16 GB Mac?

Every recipe in this folder fits inside the **same `~10.67 GiB` default GPU cap** across all 16 GB Macs. Typing speed scales with your chip's memory bandwidth:

| Your 16 GB Mac Chip | Bandwidth | Expected `Groot-19B Q4_0` Feel | Expected `LFM2.5-24B` Feel | Expected `LFM3-VL-2B` Feel |
| :--- | :---: | :--- | :--- | :--- |
| **M1 Air / Mini (Base)** | 68 GB/s | ~17–21 tok/s *(steady reading pace)* | ~24–28 tok/s *(comfortable chat)* | ~42–50 tok/s *(snappy)* |
| **M2 / M3 Air / Base** | 100 GB/s | ~25–30 tok/s *(faster than reading!)* | ~34–40 tok/s *(snappy chat)* | ~60–70 tok/s *(instant)* |
| **M4 Air / Mini (Base)** | 120 GB/s | ~30–36 tok/s *(snappy like Cloud AI)* | ~40–48 tok/s *(very fast)* | ~72–85 tok/s *(instant)* |
| **M5 Base** | 153 GB/s | ~38–44 tok/s *(very snappy)* | ~52–58 tok/s *(instant)* | ~92–105 tok/s *(instant)* |
| **M1 Pro *(physically measured)*** | **200 GB/s** | **`47.6 tok/s` (~35 words/sec)** | **`62.1 tok/s` (~46 words/sec)** | **`110.2 tok/s` (~82 words/sec)** |
| **M2 Pro** | 200 GB/s | ~48–50 tok/s *(very snappy)* | ~62–65 tok/s *(instant)* | ~110+ tok/s *(instant)* |
| **M3 Pro** | 150 GB/s | ~36–41 tok/s *(snappy)* | ~48–54 tok/s *(very fast)* | ~85–95 tok/s *(instant)* |
| **M4 Pro** | 273 GB/s | ~64–72 tok/s *(instant streaming)* | ~82–92 tok/s *(instant)* | ~145+ tok/s *(blink-and-done)* |

*Want to know your exact chip speed? Run `macos-llm-bench metal` to measure your real bandwidth in 15 seconds.*

---

## Complete Verified 16 GB Roster (All 13 Passed `6/6` Qualification Gates — Core Suite Merged in `local-ai-registry #579`)

| Recipe | Engine | Quant | Context | Decode (tok/s) | Prefill (tok/s) | Peak RSS | Download Size | Track B (28 tasks) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **[groot-19b-a3b](groot-19b-a3b/README.md)** ★ | `llama.cpp b12843` | `Q4_0` (`q4_0` KV) | `128K` | **`47.6`** | `169` | `7.31 GiB` | `10.3 GiB` | **`100.0`** (`28/28`) |
| **[qwen4-35b-a3b](qwen4-35b-a3b/README.md)** ★ | `llama.cpp b13007+` | `UD-IQ1_S` + SSD-Lazy PLE (`RB=2048`) | `128K` | **`32.0`** | `270` | `10.29 GiB` | `19.8 GiB` | **`88.6`** (3-seed `73/84`, `17/17` soak, `0.0 MiB` swap) |
| **[lfm2.5-24b-a2b](lfm2.5-24b-a2b/README.md)** ★ | `llama.cpp b12600/b12843` | `QAD-Q2_K_L` (`q8_0`/`q4_0` KV) | `128K` | **`62.1`** | `292–315` | `4.75–10.41 GiB` | `8.9 GiB` | **`90.6`** (`25/28`) |
| **[lfm3-vl-2b](lfm3-vl-2b/README.md)** ★ | `llama.cpp b12600` | `QAD-Q4_0` + Vision | `2×125K` | **`110.2`** | **`592`** | `3.13 GiB` | `1.9 GiB` | `50.0` (`15/28`, 100% Tools) |
| **[gemma-4-26b-a4b](gemma-4-26b-a4b/README.md)** ★ | `llama.cpp b12600` | `UD-IQ3_S` (`ncmoe 6`) / `UD-IQ2_M` | `2×64K` | `25.5` / `28.6` | `80` / `86` | `11.1` / `10.2 GiB` | `10.6` / `9.2 GiB` | **`96.9`** / `93.8` |
| **[nemotron-3.5-bolt-e4b](nemotron-3.5-bolt-e4b/README.md)** | `llama.cpp b12600` | `Q4_0` (`f16` KV) | `2×64K` | `44.4` | `220` | `6.64 GiB` | `5.0 GiB` | **`90.6`** (`26/28`) |
| **[nemotron-3.5-bolt-e4b-omlx](nemotron-3.5-bolt-e4b-omlx/README.md)** | `oMLX 0.8.4` | `MLX 4-bit` (`f16` KV) | `128K` | `46.7` | `222` | `4.86 GiB` | `4.11 GiB` | **`84.4`** (`24/28`, 15m soak) |
| **[qwen3.5-9b](qwen3.5-9b/README.md)** | `oMLX 0.8.4` / `llama.cpp` | `MLX 4-bit` (`TB=2048`) | `128K` | `33.9` (`20.6` llama) | `120` | `5.43 GiB` | `5.2 GiB` | **`87.5`** (`24/28`, +28.1 pts!) |
| **[ornith-1.5-35b-a3b](ornith-1.5-35b-a3b/README.md)** | `llama.cpp b12843` | `IQ2_XXS` (`RB=2048`) | `128K` | `41.2` | `138` | `6.87 GiB` | `9.6 GiB` | **`84.4`** (`23/28`) |
| **[ornith-1.5-9b](ornith-1.5-9b/README.md)** | `oMLX` / `llama.cpp` | `MLX 4-bit` (`TB=2048`) | `2×64K` | `33.9` (`27.3` llama) | `136` (`141` llama) | `5.40 GiB` | `5.2 GiB` | **`84.4`** (`23/28`) |
| **[inkling-2-mini-ora](inkling-2-mini-ora/README.md)** | `llama.cpp b12843` | `Ora 2.4 bpw` (`q8_0` KV) | `128K` | `17.5` | `35` | `9.82 GiB` | `7.23 GiB` | **`81.2`** (`24/28`, 15m soak) |
| **[gemma-4-12b](gemma-4-12b/README.md)** | `llama.cpp b12600` | `QAT Q4_0` + `Q4 MTP2` | `2×64K` | `20.7` (`18.0` plain) | `40` (`50` plain) | `7.98 GiB` | `7.6 GiB` | **`78.1`** (`24/28`, 15m soak) |
| **[bonsai-2-9b](bonsai-2-9b/README.md)** | `llama.cpp b12600` | `Ternary Q2_0` (`q8_0` KV) | `256K` | `26.9` | `60` | `6.99 GiB` | `2.8 GiB` | *6/6 Qualified* |

*(Interested in our `Inkling-2-Mini EXL3` `93.8/100` study or `51.6 tok/s` `mlx-serve` runs on 16 GB? See [`recipes/experimental/README.md`](../experimental/README.md).)*

---

## Three Golden Rules for 16 GB Macs

1. **Higher precision can actually run *faster* on M1/M2:** On `Groot-19B-A3B`, uniform 4-bit `Q4_0` (`47.6 tok/s`, `28/28`) beat 2-bit `Q2_K` (`40.4`) and 3-bit `Q3_K_M` (`34.9`) because M1 shader cores don't stall on k-quant unpacking.
2. **Always keep a `2,048`-token thinking budget on 9B–35B reasoning models:** Capping `<think>` lifted `Qwen3.5-9B` from `59.4 → 87.5` (`+28.1 pts`) while cutting total time `-32%`.
3. **Never use `temperature=0` on Gemma 4:** Always use `temperature=1.0, top_p=0.95, top_k=64` (already baked into our launch scripts!).
