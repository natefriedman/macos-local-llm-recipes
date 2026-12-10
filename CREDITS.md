# Credits & Acknowledgments

This repository contains our own independent macOS recipes, empirical test results, tuning studies, and standalone benchmark harnesses. None of these results would exist without the extraordinary open-source inference engines, qualification standards, and open-weight models built by the community below.

---

## Methodology & Qualification Rigor

- **[Sybil Solutions](https://github.com/sybil-solutions/local-ai-registry)** (`local-ai-registry` & [`inference-optimisation-skill`](https://github.com/sybil-solutions/inference-optimisation-skill)) — Pioneered the 6-gate qualification standard (`load`, `chat`, `reasoning`, `tool calling`, `long-context recall`, `decode speed`), pinned launch contracts, hardware cards, and interleaved hill-climb bracketing methodology that guided the rigor behind our testing. Our standalone `readiness` check in [`benchmarks/`](benchmarks/README.md) is an independent, self-contained implementation inspired by that 6-gate discipline; all recipes tagged "6/6 Qualified" were also verified against stock upstream Sybil `lab.py`.

---

## Native macOS Inference Engines & Core Frameworks

| Project | Creator / Maintainers | Link | Role in Our Benchmarks |
| :--- | :--- | :--- | :--- |
| **llama.cpp** | Georgi Gerganov & ggml-org contributors | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | Powered our #1 16 GB champion (`Groot-19B-A3B Q4_0`), 16 GB 128K `Qwen4-35B-A3B` (`UD-IQ1_S` + SSD-lazy PLE on `b13007`), `LFM2.5-24B`, `Ornith-1.5-35B`, `Flint-40B`, `Gemma 4`, `Welp-35B`, `Qwen3.8-27B-Pi`, and `Nemotron-3.5-Bolt-74B`. |
| **oMLX** (`v0.8.0`, `v0.8.4`, `v0.8.5`, & `v0.8.6rc1`) | Jundot | [jundot/omlx](https://github.com/jundot/omlx) · [omlx.ai](https://omlx.ai) | Powered our #1 128 GB daily driver (`Qwen3.8-Flash-Next oQ4e`), `Qwen4-35B-A3B` (`93.4` 3-seed & `6,142 tok/s` prefill + Vision), `HY-4.0-Flash 220B + 64B SSD Engram`, `Swift-1.5-27B`, `Qwen3.8-27B`, `GLM-5.3-Flash 320B` SSD expert offload, `Gemma 4 26B`, and 16 GB `Qwen3.5-9B` / `Ornith-1.5-9B` + thinking budgets & persistent SSD prefix caching. |
| **TensorFold** (`v1.4.2` & `v1.3.7` `inkling2-exl3` fork) | Ash Hart (`ashhart`, upstream) · Grant Overton (`grant-ai`, EXL3 PR branch) | [ashhart/TensorFold](https://github.com/ashhart/TensorFold) · [grantoverton/TensorFold-pr](https://github.com/grantoverton/TensorFold-pr) · [Inkling-2-Mini-EXL3](https://huggingface.co/grant-ai/Inkling-2-Mini-EXL3) | Powered our all-time M5 Max Lab decode peak (`Nemotron-3.5-Lightning-30B` at `307.1 tok/s` on `v1.4.2`), `Inkling-2-Mini EXL3 V2` (`92.0` 3-seed `65/72`, `105.9–165.0 tok/s`) & V1 (`375.6` `n=8` agg, `25/30` Cortheon AIME), and our M1 Pro 16 GB `93.8` Track B study (earlier `v1.3.7` `inkling2-exl3` PR fork). |
| **mlx-serve** (`v26.12.2` / `v26.12.1` / `v26.11.4`) | ddalcu | [ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve) | Powered `Qwen4-35B-A3B` 256K + Vision (`150.5–186.0 / 4,593–4,694` with `1207` MTP; `134.5 / 4,131` in `#651`), `Gemma 4 26B` (`130.9 tok/s`, `84.4` Track B with fixed `#1445`), `LFM2.5-24B 6-bit` (`164.3 tok/s` / `5,265` true prefill), `DeepSeek-V4-Flash 284B` (`ds4`), and `Inkling-2-Mini` 4-bit + DFlash2. |
| **Splash** (`v1.8.0` / `v1.7.8` / `v1.7.6`) | incoai | [incoai/splash](https://github.com/incoai/splash) | Powered our fastest Track B `Qwen4-35B-A3B` recipes (`v1.8.0` `317.7 tok/s` Track B, `48/48` 128K `int8` & `32/32` 256K `nvfp4` clean soaks; `v1.7.8` `94.8` 3-seed `67/72`; `v1.7.6` `213.9 tok/s` peak in `#651`) and `Inkling-2-Mini` 4-bit `DFlash2` (`88.9` 3-seed). |
| **Slotstream** (`v0.2.28`) | carloslfu | [carloslfu/slotstream](https://github.com/carloslfu/slotstream) | Lookahead Slotpack & expert-streaming baseline for `Qwen3.8-Flash-Next` (reproducing Sybil PR #505). |
| **Apple MLX** | Apple Machine Learning Research | [ml-explore/mlx](https://github.com/ml-explore/mlx) | Core Apple Silicon GPU array & Metal kernel framework powering `oMLX`, `mlx-serve`, and our stabilized Metal bandwidth/GEMM probe. |
| **ds4** | Salvatore Sanfilippo (`antirez`) | [antirez/ds4](https://github.com/antirez/ds4) · [deepseek-v4-gguf](https://huggingface.co/antirez/deepseek-v4-gguf) | Native Metal engine & IQ2XXS imatrix quantization enabling resident 284B `DeepSeek-V4-Flash` on 128 GB Apple Silicon. |
| **Cortheon** (`@8b06d65` & `v2.11.0+ @39ffb57`) | Ash Hart (`ashhart`) | [ashhart/Cortheon](https://github.com/ashhart/Cortheon) | Unmodified test-time compute verification harness (`ReasonForge v5`, `CodeForge v8`, `SpecVerify`) used in our M5 Max scaling studies (`30/30` Flash-Next & `28/30` Qwen4 AIME 2025, `29/30` SpecVerify, `26/32` & `18/32` LiveCodeBench v6 Hard, `9/30` BigCodeBench-Hard). |

---

## Model Labs & Community Quantizers

Every model checkpoint in this repository is pinned to an exact upstream Hugging Face revision and remains governed by its upstream license. Special thanks to:

- **Model Labs:** Qwen Team, Thinking Machines Lab (`Inkling-2-Mini`), NVIDIA (`Nemotron-3.5`), Google DeepMind (`Gemma 4`), Liquid AI (`LFM2.5` & `LFM3-VL`), Z.ai (`GLM-5.3`), DeepSeek (`DeepSeek-V4`), Tencent Hunyuan (`HY-4.0`), Ornith AI (`Ornith-1.5`), GrootTeam (`Groot-19B`), Quaedra (`Welp-35B`), Poolside (`Laguna-S`), Prism ML (`Ternary-Bonsai`).
- **Quantizers & Drafter Authors:** Jundot (`oQ4e`/`oQ2e`/`oQ4h`), Grant Overton (`grant-ai` EXL3), bartowski, Unsloth, RadixArk (`Qwen4-35B-A3B-Dflash2`), `incoai` (`Qwen4-35B-A3B-DFlash2` & `Inkling-2-Mini-DFlash2`), Ora Computing (`Inkling-2-Mini-Ora-GGUF`), `mlx-community`, `lmstudio-community`, `scottlowry`, `bytkim`, `antirez`, `TensorFold`, and `ggml-org`.
- **Community Verifiers:** Independent Apple Silicon contributors (including `amsterdamboomer`) who reproduced, challenged, and validated configurations on separate Macs.
