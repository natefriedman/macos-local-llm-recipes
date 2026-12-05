# Empirical Findings & Proven Anti-Patterns

Across **95+ hours of dedicated Apple Silicon benchmarking** (16 GB M1 Pro & 128 GB M5 Max, 28 models, 5 native engines, 1,250+ graded coding/math/tool/long-context tasks), we uncovered several findings that directly contradict common local-LLM folklore. Knowing these saves hours of wasted downloads and bad configs.

---

## 1. The #1 Local AI Unlock Isn't Quantization — It's Capping `<think>`

**Finding:** Uncapped `<think>` chains accounted for **nearly 100% of failures** on our top reasoning models (`Qwen3.8-Flash-Next`, `GLM-5.3-Flash`, `Qwen3.8-27B`, `Nemotron-3.5-Lightning`, `Qwen3.5-9B`). Every one of those models was near-100% accurate whenever it actually finished before hitting `max_tokens`.

Adding a server-side thinking budget (`TB=2048` on 16 GB, `TB=3072` on 128 GB) **simultaneously boosted intelligence AND slashed latency**:

| Model & Engine | Uncapped Score | Bounded Score | Accuracy Gain | Wall-Time Change |
| :--- | :---: | :---: | :---: | :---: |
| **`Qwen3.5-9B`** (`oMLX 0.8.4`, M1 Pro 16 GB, `TB=2048`) | `59.4` (`17/28`) | **`87.5`** (`24/28`) | **`+28.1 pts`** | **`-32%`** (`60.8m → 41.3m`) |
| **`Qwen3.8-Flash-Next oQ4e`** (`oMLX 0.8.0`, M5 Max, `TB=3072`) | `77.1` (`17/24`) | **`96.9`** (`23/24`) | **`+19.8 pts`** | **`-32%`** (`16.6m → 11.2m`) |
| **`GLM-5.3-Flash 320B`** (`oMLX 0.8.0`, M5 Max, `TB=3072`) | `65.6` (`14/24`) | **`83.3`** (`19/24`) | **`+17.7 pts`** | **`-40%`** (`56.5m → 33.8m`) |
| **`Qwen3.8-27B-Pi`** (`llama.cpp`, M5 Max Sweep C, `RB=2048`) | `75.0` (`14/20`) | **`91.7`** (`18/20`) | **`+16.7 pts`** | **`-50%`** (`41.2m → 20.8m`) |
| **`Nemotron-3.5-Lightning`** (`TensorFold`, M5 Max, `TB=3072`) | `67.7` (`15/24`) | **`74.0`** (`17/24`) | **`+6.3 pts`** | **`-25%`** (`8.0m → 6.0m`) |
| **`Qwen3.8-27B`** (`oMLX 0.8.0`, M5 Max, `TB=3072`) | `78.1` (`17/24`) | **`83.3`** (`19/24`) | **`+5.2 pts`** | **`-34%`** (`30.7m → 20.4m`) |
| **`Ornith-1.5-9B`** (`oMLX 0.8.4`, M1 Pro 16 GB, `TB=2048`) | `81.2` (`22/28`) | **`84.4`** (`23/28`) | **`+3.2 pts`** | **`-28%`** (`34.8m → 25.0m`) |
| **`Ornith-1.5-35B`** (`llama.cpp`, M1 Pro 16 GB, `RB=2048`) | `81.2` (`22/28`) | **`84.4`** (`23/28`) | **`+3.2 pts`** | **`-31%`** (`33.1m → 22.8m`) |
| **`Inkling-2-Mini EXL3`** (`TensorFold`, M5 Max, `TB=3072`) | `87.5` (`20/24`) | **`90.6`** (`21/24`) | **`+3.1 pts`** | **`-17%`** (`8.4m → 7.0m`) |

> **Anti-pattern:** Running reasoning models uncapped and wondering why they feel slow or cut off mid-code.

---

## 2. 4-Bit Mid-Large Beats 2-Bit Giant (The 128 GB Verdict)

On a 128 GB Mac, it is tempting to chase the biggest parameter count (`GLM-5.3-Flash 320B` at 2-bit `oQ2e`). Our Track B v2 A/B settled this cleanly:
- **4-bit `Qwen3.8-Flash-Next oQ4e` (`TB=3072`):** **`96.9`** single-seed / **`93.1`** 3-seed (`66/72`), `11.2 min` total wall (`86.5 tok/s`).
- **4-bit `HY-4.0-Flash 220B + 64B SSD Engram` (`oQ4h`, `TB=3072`):** **`96.9`** (`23/24`) at `47.6 tok/s`.
- **2-bit `GLM-5.3-Flash 320B oQ2e` (`TB=3072`):** **`83.3`** (`19/24`) in `33.8 min` (`41.1 tok/s`), with genuine 2-bit coding syntax, logic, and arithmetic errors.
- Even **284B `DeepSeek-V4-Flash IQ2XXS`** (`87.5` uncapped) beat 2-bit GLM-320B, while **9.4 GiB `Inkling-2-Mini EXL3` (`90.3` 3-seed)** and **11 GiB `Groot-19B Q4_K_M` (`91.3` 3-seed)** beat GLM-320B at 3×–4× the speed!

> **Takeaway:** Choose **4-bit (`oQ4e`/`oQ4h`/`Q4_K_M`)** or **sensitivity-healed `EXL3`** over naive 2-bit giants for daily coding and reasoning.

---

## 3. The 2-Bit ALU Trap on Older Apple Silicon (Where *Higher* Precision Is *Faster*!)

Everyone assumes fewer bits = higher `tok/s`. On a 2021 **16 GB M1 Pro** (`4.78 TFLOP/s` FP16 GPU):
- `Groot-19B-A3B` **`Q3_K_M`**: `34.9 tok/s`
- `Groot-19B-A3B` **`Q2_K`**: `40.4 tok/s` (`96.9` Track B)
- `Groot-19B-A3B` **`Q4_0`**: **`44.7 → 47.6 tok/s`** (`100.0` / `28/28` Track B!)

Why? Complex k-quant bitwise unpacking bottlenecks older M1/M2 shader ALUs, whereas uniform `Q4_0` dequantizes cheaply and rides straight on memory bandwidth.

---

## 4. When 90.6% Speculative Acceptance Still Slows You Down (MoE vs. Dense MTP)

On bandwidth-limited 16 GB M1 Pro (`168.6 GB/s`):
- **MoE + MTP slowed down:** `Groot-19B Q3_K_M` + built-in MTP hit **79.1%–90.6% acceptance** yet decoded **-9.5% slower** (`31.6` vs `34.9 tok/s`). Verifying 2 tokens simultaneously in an MoE activates a *larger union of experts*, costing more memory reads than the accepted draft token saves.
- **Dense + MTP sped up:** `Gemma 4 12B QAT` (dense) reuses the exact same weights during verification and gained **`+15.6%` to `+26.8%`** (`18.0 → 20.8 tok/s`).
- **High-bandwidth M5 Max (`524.6 GB/s`):** Here, MTP & DFlash2 shine even on MoEs (`Ornith-1.5-35B` jumped `126.5 → 141.3 tok/s`; `Inkling-2-Mini EXL3` hit `145.7–180.3 tok/s`; `Nemotron-3.5-Lightning` hit `288.9 tok/s`).

---

## 5. Never Use Greedy Decoding (`temperature=0`) on Gemma 4

On `Gemma 4 26B`, setting `temperature=0.0` trapped the model in 6,144-token circular reasoning loops on 10 out of 10 failures (`68.8` Track B). Switching to Google's recommended **`temperature=1.0, top_p=0.95, top_k=64`** jumped its score **`+21.8 points` to `90.6`** (and `96.9` on `IQ3_S`)!

---

## 6. 2-Bit QAD Beats 3-Bit Post-Training Quantization

On `LFM2.5-24B-A2B` (16 GB M1 Pro), Liquid AI's **2-bit QAD** (`QAD-Q2_K_L`) strictly dominated 3-bit PTQ (`UD-Q3_K_XL`) on every axis:
- **Higher intelligence:** `90.6` vs `87.5` Track B
- **Faster decode & prefill:** `62.1 / 292–315 tok/s` vs `54.7 / 227 tok/s`
- **34% less RAM:** `4.75–10.4 GiB` vs higher footprint.

---

## 7. Zero Measurable Loss From M5 `A8` Prefill, `TQ4 KV`, and `2.49 bpw` EXL3

Controlled A/B trials on Track B v2 proved:
- On `Qwen3.8-Flash-Next`: `A8` INT8 prefill (`+24–30%` prefill speed on M5 NAX) and 4-bit `TurboQuant KV` showed **zero accuracy loss** vs. lossless `A16 + F16 KV` (`100%` accurate whenever finished).
- On `Inkling-2-Mini`: Grant Overton's `2.49 bpw` KL-healed `EXL3` tied `4-bit` MLX dead-even uncapped (`87.5`, `20/24` each) and scored `90.3` across 3 seeds at `TB=3072` in just `9.4 GiB`!

---

## 8. "Newer" or "Fancier" Isn't Always Faster — Version & Flag Traps

- **Pin `oMLX 0.8.0` for `Qwen3.8-Flash-Next` & `GLM-5.3-Flash 320B`:** Holds our verified `0`-swapout merged compliance runs ([`#568`](https://github.com/sybil-solutions/local-ai-registry/pull/568), [`#577`](https://github.com/sybil-solutions/local-ai-registry/pull/577)) including `107.9 tok/s` on `Flash-Next` and `31.7–37.9 tok/s` 128K lab decode (`618–662 tok/s` prefill) on 320B `GLM-5.3-Flash` (`94%` residency + `--memory-guard aggressive`). *(Correction `2026-12-05`: an earlier note flagging an `oMLX 0.8.4` GLM slowdown was retracted after raw `server.log` inspection showed the `0.8.4` sample hit cold `MTP[0]` vs warmed `MTP[5]`; warm `oMLX 0.8.4` sustained `~54.5 tok/s` on the same prompt. See [CORRECTIONS.md](../CORRECTIONS.md).)*
- **`oMLX 0.8.4` `chunked_prefill: true` recall observation (single-seed `941`):** Cut 2-client `Flash-Next` TTFT `18.80 s → 2.10 s`, while dropping 1 of 3 needles on the preempted 56K prompt in both arms (`balanced` and `decode`; not yet re-tested on `0.8.5`). For interactive 2-client serving with verified `3/3` recall, **`Flint-40B` (`llama.cpp -b 2048 -ub 2048`, `2.90 s` TTFT)** remains our verified baseline.
- **Disabling tree verify helped `mlx-serve` single-stream greedy:** Setting `MLX_SERVE_INKLING2_TREE=0` (plain chain) lifted `Inkling-2-Mini` 4-bit pooled decode **`+5.8%`** (`123.6 → 130.7 tok/s`, `+11.8%` on prose).
- **Disabling `ds4` MTP helped 284B `DeepSeek-V4-Flash`:** `--no-ds4-mtp` ran **`+10.5%` faster** (`43.1` vs `38.7–39.4 tok/s`) because saving 3.6 GiB of mmap avoided shrinking prefill chunks from `8192 → 4096`.
- **`--memory-guard aggressive` on 320B GLM:** Switching from `balanced` to `aggressive` eliminated `2,082` throttle events down to `0` and boosted prefill **`3.7×`** (`182 → 682 tok/s`) with `0.0 MiB` swap.

---

## 9. Test-Time Compute (`Cortheon`) Turns a 128 GB Laptop Into a Frontier Math/Code Engine

Stacking unmodified [`ashhart/Cortheon`](https://github.com/ashhart/Cortheon) onto our tuned M5 Max servers produced **+41 fixed / 0 broken** across four official benchmarks:
- **AIME 2025 (`Flash-Next oQ4e`, ReasonForge v5):** `14/30` → **`30/30` (`100.0%`)**
- **SpecVerify Dual-Server (`Inkling EXL3` 9.4 GiB → `Flash-Next`):** **`29/30` (`96.7%`)**, `14/14` (`100%`) drafter precision in **`9.13 s`** per accepted problem (`12×` faster than BF16 reference)
- **Standalone `Inkling-2-Mini EXL3` (9.4 GiB):** `9/30` → **`25/30` (`83.3%`)** in `61.7 s` (`0` swapouts)
- **LiveCodeBench v6 Hard (32 ABC Hard, CodeForge v8):** `19/32` → **`26/32` (`81.25%`)**
- **BigCodeBench-Hard (30 instruct):** `7/30` → **`9/30` (`30.0%`)**

---

## 10. Stabilized Hardware Measurement Matters

Early single-copy Metal bandwidth probes swung wildly from `195.8 GB/s` to `445.6 GB/s` because a single ~1 ms copy was drowned in GPU clock ramp-up and dispatch jitter. Chaining **32 sequential 256 MB GPU copies** ([`benchmarks/macos_llm_bench/metal_probe.py`](../benchmarks/macos_llm_bench/metal_probe.py)) snapped the M5 Max reading to **`524.6 GB/s` (`< 1%` jitter)** and M1 Pro to **`168.6 GB/s`**.
