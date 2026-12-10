# 128 GB+ Mac Recipes (Apple M3/M4/M5 Max & Ultra)

**Default macOS Metal GPU Budget:** `~96–107.5 GiB` (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Physically Measured On:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured R+W bandwidth, `58.1 TFLOP/s` FP16 GEMM, macOS 27.2.1)  
**Compatible With:** 128 GB, 192 GB, 256 GB, and 512 GB Apple Silicon Macs (MacBook Pro & Mac Studio).

> **Headline:** A single silent 128 GB MacBook Pro with zero `sudo` tweaks runs **4-bit frontier MoEs (`Qwen3.8-Flash-Next`, `HY-4.0-Flash 220B`)**, **resident 284B `DeepSeek-V4-Flash`**, and **320B `GLM-5.3-Flash`** at full `128K–256K` context — scoring **`96.9 / 100`** on Track B v2, **`30/30` (`100%`)** on AIME 2025, and **`26/32` (`81.25%`)** on LiveCodeBench v6 Hard!

---

## Pick Your 128 GB Flagship in 30 Seconds

| If You Want... | Pick This Recipe | Setup | Typing Feel (M5 Max) | Frontier Intelligence (Track B v2) | Highlight |
| :--- | :--- | :---: | :--- | :---: | :--- |
| 🏆 **#1 Overall Daily Driver & Intelligence King** *(start here!)* | **[Qwen3.8-Flash-Next (`oQ4e`, `oMLX 0.8.0`)](qwen3.8-flash-next/README.md)** | 🟡 Moderate (`oMLX 0.8.0`) | **Instant streaming** (`107.9` Lab / `87.6` short, ~65–80 words/s) | **`96.9`** seed-42 · **`93.1`** 3-seed (`66/72`) | Beats RTX 5090 32 GB; `8 GB` hot cache cuts 116K TTFT **`14.2×`** (`44.7s → 3.15s`); `256K` option |
| 🥇 **Tied #1 Intelligence (`220B MoE + 64B SSD Engram`)** | **[HY-4.0-Flash (`oQ4h`, `oMLX 0.8.4`)](hy-4.0-flash-220b/README.md)** | 🟡 Moderate (`oMLX 0.8.4`) | **Faster than reading** (`35.6` Lab / `47.6` short, ~35 words/s) | **`96.9`** (`23/24`, `TB=3072`) | `100%` Math/Tools/LC + Vision; `0.0 MiB` swap; beats DGX Spark GB10 by `+45%` dec / `+95%` pref |
| 🧪 **Maximum Math & Hard Coding (`30/30` AIME, `26/32` LCB Hard)** | **[Cortheon Test-Time Scaling & SpecVerify](cortheon-test-time-scaling/README.md)** | 🔴 Advanced | Dual-server `9.13 s` drafter accept / `118–137 s` deep solve | **`30/30` Flash-Next & `28/30` Qwen4 AIME** · **`26/32` LCB Hard** | Runs `Inkling EXL3` (9.4 GiB) + `Flash-Next` simultaneously in 128 GB (`29/30` SpecVerify); `Qwen4-35B` hits `28/30` AIME in `48–64 GB+` |
| 🧠 **284B Resident Metal (`ds4`)** | **[DeepSeek-V4-Flash 0731 (`284B IQ2XXS`)](deepseek-v4-flash-284b/README.md)** | 🟡 Moderate (`mlx-serve`) | **Faster than reading** (`43.1 tok/s` / `515` pref) | **`87.5`** (`20/24`, uncapped; `100%` Math/Tools/LC) | `+56%` faster than published `ds4` M5 Max reference (`--no-ds4-mtp`) |
| 🐘 **320B SSD Expert Offload (`0.0 MiB` swap-out)** | **[GLM-5.3-Flash 320B (`oQ2e`, `oMLX 0.8.0`)](glm-5.3-flash-320b/README.md)** | 🟡 Moderate (`oMLX 0.8.0`) | **Faster than reading** (`31.7–37.9` Lab / `618–662` pref) | `83.3` (`19/24`, `TB=3072`) | Impressive 320B offload proof — *note: 4-bit `Flash-Next` beats 2-bit GLM on both speed & quality* |

*(Also see [`24gb/`](../24gb/README.md), [`32gb-36gb/`](../32gb-36gb/README.md), and [`48gb-64gb/`](../48gb-64gb/README.md) for our ultra-fast M5 Max Pareto frontier models: **`Qwen4-35B-A3B`** at **`94.8`** `67/72` (`Splash 1.7.8`) / **`93.4`** `66/72` (`oMLX 0.8.5` `1207` MTP) / `317.7 tok/s` (`Splash 1.8.0`), **`Inkling-2-Mini EXL3 V2`** at **`92.0`** `65/72`, **`Groot-19B Q4_K_M`** at **`91.3`** `64/72`, **`Bolt-74B`** at **`90.3`** `63/72`, and **`Nemotron-3.5-Lightning-30B`** at **`307.1 tok/s` peak (`266.2` med)**!)*

---

## Complete 128 GB M5 Max Empirical Pareto Frontier (Track B v2, 24 Hard Tasks)

| Rank | Model & Serving Config | Memory Tier | Thinking Budget | **Composite** | Raw | Short / LC Decode (tok/s) | Median Time/Task |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1 (tie)** | **[Qwen3.8-Flash-Next `oQ4e`](qwen3.8-flash-next/README.md)** (`oMLX 0.8.0`, A8 + F16 KV) ★ | `128gb` | `TB=3072` | **`96.9`** *(3-seed `93.1`)* | `23/24` *(`66/72`)* | `87.6 / 79.4` | `31.2 s` |
| **1 (tie)** | **[HY-4.0-Flash 220B `oQ4h`](hy-4.0-flash-220b/README.md)** (`oMLX 0.8.4`, TQ4 KV) ★ | `128gb` | `TB=3072` | **`96.9`** | `23/24` | `47.6 / 53.0` | `38.2 s` |
| **3** | **[Qwen4-35B-A3B `UD-Q4_K_M`](../48gb-64gb/qwen4-35b-a3b/README.md)** (`Splash 1.7.8` / `1.8.0` + `DFlash2`) ★ | `48gb-64gb` | `TB=3072` | **`94.8`** *(`1.7.8`)* / **`91.3`** *(`1.8.0`)* *(3-seed)* | `67/72` / `64/72` | **`317.7 / 308.8`** | *Fastest frontier!* |
| **4** | **[Qwen4-35B-A3B `oQ4e-mtp`](../48gb-64gb/qwen4-35b-a3b-omlx/README.md)** (`oMLX 0.8.5` `1207` MTP, Vision) ★ | `48gb-64gb` | `TB=3072` | **`93.4`** *(3-seed)* | `66/72` | **`218.9 / 159.7`** | *Top Vision 3-seed!* |
| **5** | **[Inkling-2-Mini `oQ4e`](../32gb-36gb/inkling-2-mini-4bit/README.md)** (`oMLX 0.8.4`, A8 + MTP) ★ | `32gb-36gb` | `TB=3072` | **`92.7`** | `22/24` | `106.0 / 85.5` | `22.5 s` |
| **6** | **[Inkling-2-Mini `EXL3 V2`](../24gb/inkling-2-mini-exl3/README.md)** (`TensorFold 1.4.2`, 9.4 GiB) ★ | `24gb` | `TB=3072` | **`92.0`** *(3-seed; V1 `90.3`)* | `65/72` | `125.2 / 73.1` | `0` truncs |
| **7** | **[Groot-19B `Q4_K_M`](../24gb/groot-19b-a3b-q4km/README.md)** (`llama.cpp`) ★ | `24gb` | Uncapped | **`91.3`** *(3-seed)* | `64/72` | `132.2 / 78.4` | `25.7 s` |
| **8** | **[Qwen3.8-27B-Pi `Q4_K_M`](../32gb-36gb/qwen3.8-27b-pi/README.md)** (`llama.cpp`) | `32gb-36gb` | `RB=2048` | **`90.6`** | `21/24` | `27.4 / 20.3` | `76.0 s` |
| **9** | **[Nemotron-3.5-Bolt 74B](../48gb-64gb/nemotron-3.5-bolt-74b-a9b/README.md)** (`llama.cpp b12843`) | `48gb-64gb` | `RB=3072` | **`90.3`** *(3-seed)* | `63/72` | `55.9 / 44.7` | `1` trunc |
| **10** | **[DeepSeek-V4-Flash 284B](deepseek-v4-flash-284b/README.md)** (`mlx-serve ds4`) | `128gb` | Uncapped | **`87.5`** | `20/24` | `44.4 / 34.2` | `55.5 s` |
| **11 (tie)** | **[Ornith-1.5-35B `Q4_K_M`](../32gb-36gb/ornith-1.5-35b-a3b-q4km/README.md)** (`llama.cpp` + MTP1) ★ | `32gb-36gb` | `RB=3072` | **`86.5`** | `20/24` | **`161.4 / 91.5`** | **`14.7 s`** |
| **11 (tie)** | **[Swift-1.5-27B `oQ4e`](../32gb-36gb/swift-1.5-qwen3.8-27b/README.md)** (`oMLX 0.8.4`) | `32gb-36gb` | `TB=3072` | **`86.5`** | `20/24` | `69.9 / 54.6` | `28.5 s` |
| **13** | **[Gemma 4 26B `QAT4`](../32gb-36gb/gemma-4-26b-a4b-mlx-serve/README.md)** (`mlx-serve 26.12.1`) | `32gb-36gb` | `RB=3072` | **`84.4`** | `20/24` | `126.1 / 77.3` | `29.3 s` |
| **14** | **[GLM-5.3-Flash 320B `oQ2e`](glm-5.3-flash-320b/README.md)** (`oMLX 0.8.0`, 94% res) | `128gb` | `TB=3072` | `83.3` | `19/24` | `41.1 / 43.1` | `78.5 s` |
| **Speed King** | **[Nemotron-3.5-Lightning 30B](../32gb-36gb/nemotron-3.5-lightning-30b/README.md)** (`TensorFold 1.4.2`) ★ | `32gb-36gb` | `TB=4096` | `75.0` *(3-seed)* | `53/72` | **`281.0 / 277.2`** | *307.1 Lab peak!* |

---

## Essential 128 GB macOS Tips

- **Match each recipe's pinned `oMLX` environment (`0.8.0` for `Flash-Next` / `GLM-320B`, `0.8.4` for `HY-4.0-Flash`)** (see [`engines/omlx.md`](../../engines/omlx.md)).
- **Turn on `8 GB` hot prefix cache** (or `4 GB` hot + `16 GB` persistent SSD cache) on `Qwen3.8-Flash-Next` for coding sessions — cuts warm 116K–119K waits **8×–14×**!
- **M3/M4 Max 128 GB note:** Disable `a8_prefill_enabled` (set to `false`) on non-M5 Macs.
