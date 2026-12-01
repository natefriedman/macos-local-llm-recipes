# Experimental, Patched & Caveated Configurations

Every recipe in [`16gb/`](../16gb/README.md), [`24gb/`](../24gb/README.md), [`32gb-36gb/`](../32gb-36gb/README.md), [`48gb-64gb/`](../48gb-64gb/README.md), and [`128gb/`](../128gb/README.md) passed full 6-gate qualification under out-of-the-box macOS defaults with clean repeatability.

This folder documents **high-interest configurations that we tested and found valuable, but deliberately held out of "Recommended"** due to a local patch, single-pass status, sub-15 tok/s speed, parser/thinking caveat, or upstream bug.

---

## 1. 16 GB Pre-M5 Macs: `Inkling-2-Mini-EXL3` (`TensorFold 1.3.7` + Opt-In Margin Patch)

- **Tested Hardware:** Apple M1 Pro 16 GB (`168.6 GB/s`, non-M5 GPU)
- **Weights:** `grant-ai/Inkling-2-Mini-EXL3@4817f55213852ac0d34f18c6d289dec8ddef07d2` (`9.41 GiB`)
- **Measured Result:**
  - **Track B (28 tasks, `--drafter none --thinking-budget 2048`):** **`93.8 / 100` (`26/28`)** — #3 highest intelligence of all 17 runs on 16 GB M1 Pro (`100%` Math, `100%` 16–32K Recall, `87.5%` Coding, `87.5%` Tools, **lowest token usage of any model at `797` avg tok/task**, `0` truncations!)
  - **Max Context:** `56,128` tokens (`10.63 GiB` resident + `1.12 GiB` FP8 KV = `11.75 GiB` Metal working set)
  - **Speed:** `10.0 tok/s` decode (`9.5–11.4`), `100.4 tok/s` prefill at 16K–33K (`DFlash2` ON hit `15.3 tok/s` short chat / `9.8 tok/s` CoT at `33,984` max ctx).
- **Why Experimental (not in `recipes/16gb/`):**
  1. On pre-M5 GPUs (`tensorUnits=false`), `TensorFold` dequantizes Block-FP8 dense/unembed weights into `2,111.9 MiB` BF16 (`10.63 GiB` resident). Because stock `inkling2_exl3.zig:cacheBudget()` subtracts a hardcoded `2.0 GiB` margin from `12.0 GiB` (`10.0 GiB` cap), stock `TensorFold` refuses to boot (`budget=0`). Unlocking it required an opt-in `TF_INK_MARGIN_MB=256` local patch + `TF_INK_PREFILL_CHUNK_4096=0` + `TF_INK_GLOBAL_KV_FP8=1`.
  2. Max context on 16 GB pre-M5 (`56K`) is below the `128K` qualification floor, and `10.0 tok/s` is below our `15 tok/s` floor.
  3. On **M5 (NAX)** or **24 GB+ Macs**, both constraints disappear — see the fully qualified [`recipes/24gb/inkling-2-mini-exl3/`](../24gb/inkling-2-mini-exl3/README.md)!

---

## 2. 16 GB Macs: `mlx-serve 26.11.4` Raw-Speed Leaders (Awaiting `--default-thinking` Flag)

On 16 GB M1 Pro, `mlx-serve 26.11.4` delivered the **fastest raw MLX speeds at half the RSS (`2.57–2.76 GiB`)**:
- **`Nemotron-3.5-Bolt-E4B` MLX 4-bit:** **`51.6 tok/s`** decode (`+16.2%` vs `llama.cpp` `44.4`, `94.1 tok/s` PLD on tool turns) / `214` pref, `2.76 GiB` RSS (`1×128K`).
- **`Qwen3.5-9B` MLX 4-bit (`kv4 + PLD`):** **`35.8 tok/s`** (`+6.2%` vs `oMLX`, `+73.8%` vs `llama.cpp`) / `98` pref, `2.57 GiB` RSS (`1×128K`).
- **`Ornith-1.5-9B` MLX 4-bit (`kv8 + PLD`):** **`35.7 tok/s`** (`+9.5%` vs `oMLX`) / `98` pref (`+128%` vs `oMLX`), `2.67 GiB` RSS (`1×128K`).
- **Why Experimental:** `mlx-serve 26.11.4` defaulted `enable_thinking=false` when the client omitted `chat_template_kwargs` (even with `model-settings.json` for `--model` CLI launches), missing the separate-reasoning gate (`5/6`). If your client explicitly sends `"chat_template_kwargs": {"enable_thinking": true}`, these run great today!

---

## 3. 32 GB+ / M5 Max: `Gemma 4 26B-A4B` (`mlx-serve 26.11.4`, `130.9 tok/s`)

- **Weights:** `lmstudio-community/gemma-4-26B-A4B-it-QAT-MLX-4bit@aa5e2e50376f54254d503276ca2222ea8569b95e` + `google/gemma-4-26B-A4B-it-assistant@6e5aaaf4c42b98394530b8fda2e95cadd65c151c`
- **Measured Result:** Passed 6/6 on Pass #1 at **`130.9 tok/s` decode / `1,071` prefill** (faster decode than an NVIDIA RTX 6000 Ada 48 GB!).
- **Why Experimental:**
  1. Confirmation pass #2 hit a 22-minute Lab timeout and is pending clean dual-pass verification.
  2. `mlx-serve 26.11.4`'s `--reasoning-budget 3072` flag did not cap Gemma 4 thinking tokens (scoring `60.4` with 9 truncations in Track B v2). Until fixed, use our verified **[`oMLX 0.8.4` Gemma 4 26B recipe](../32gb-36gb/gemma-4-26b-a4b-qat4/README.md)** (`83.2 tok/s`, **`80.2`** Track B v2 with `TB=3072`).

---

## 4. 64 GB+ / M5 Max: `Laguna-S-2.1` (`oMLX 0.8.4`) & `Muse-Glimmer-30B` (`mlx-serve`)

- **`Laguna-S-2.1 oQ4e` + Poolside `DFlash` (4-bit quantized drafter, `oMLX 0.8.4`, `~62 GiB`):** `58.1 tok/s` Lab / `95.3` short / `811` pref, **`82.3` (`19/24`)** Track B v2 (`TB=3072`, `8.3 s` median task wall — `100%` Tools & 64K–110K LC). Held out of recommended because it scored `5/6` on strict Lab reasoning-parser extraction (`thinking_chars=0`). Note: `mlx-serve 26.11.4` threw `MissingWeight` on the `oQ4e` layout.
- **`Muse-Glimmer-30B` (`ddalcu/Muse-Glimmer-30B-MLX-Serve-4bit`, `mlx-serve 26.11.4`, `~20 GiB`):** `33.0 tok/s` / `658` pref (`5/6`, `reasoning: False`).

---

## 5. Known Upstream Bugs We Caught (Do NOT Enable Yet!)

| Engine & Feature | Observed Behavior | Verified Safe Alternative |
| :--- | :--- | :--- |
| **`oMLX 0.8.4` `chunked_prefill: true` + `concurrent_priority: decode`** (2-client `Flash-Next`) | Slashed 2-client contended short TTFT from `18.80 s → 2.10 s`, **but reproducibly dropped 1 of 3 recall needles on the preempted 56K prompt** across both `balanced` and `decode` arms. | Use [`Flint-40B` (`llama.cpp -b 2048 -ub 2048`)](../48gb-64gb/flint-40b-a2.5b/README.md) (`2.90 s` TTFT, `3/3` recall). |
| **`oMLX 0.8.4` on 320B `GLM-5.3-Flash`** | Regressed full-32K decode from **`48.1 tok/s` (`0.8.0`) → `11.8 tok/s` (`0.8.4`)**. | Pin **`oMLX 0.8.0`** ([`recipes/128gb/glm-5.3-flash-320b/`](../128gb/glm-5.3-flash-320b/README.md)). |
| **`oMLX 0.8.4` `qwen35_ane_prefill_enabled: true`** on 16 GB Macs | OOM'd at 106K context due to ANE compile buffers (`Ornith-1.5-9B`). | Keep `qwen35_ane_prefill_enabled: false`. |
| **`oMLX 0.8.4` `2×64K` with `max_tokens=65536`** on 16 GB | Hit a streaming speed-gate hang on `Ornith-9B` and `Bolt-E4B` (non-streaming Track B with explicit `max_tokens` ran cleanly). | Use `1×128K` on `Qwen3.5-9B` or explicit `max_tokens` (`4096–8192`). |
