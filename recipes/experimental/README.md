# Experimental, Patched & Caveated Configurations

Every recipe in [`8gb/`](../8gb/README.md), [`16gb/`](../16gb/README.md), [`24gb/`](../24gb/README.md), [`32gb-36gb/`](../32gb-36gb/README.md), [`48gb-64gb/`](../48gb-64gb/README.md), and [`128gb/`](../128gb/README.md) passed full 6-gate qualification under out-of-the-box macOS defaults with clean repeatability.

This folder documents **high-interest configurations that we tested and found valuable, but deliberately held out of "Recommended"** due to a local patch, swap pressure, sub-15 tok/s speed, parser/thinking caveat, or upstream bug.

*(Promoted to Recommended on `2026-12-05`: **[`Inkling-2-Mini-Ora-2.4bpw`](../16gb/inkling-2-mini-ora/README.md)** graduated to `16gb/` after passing `6/6 ×2` + 15m soak with `0` swapouts, and **[`Gemma 4 26B-A4B` (`mlx-serve 26.12.1+`)](../32gb-36gb/gemma-4-26b-a4b-mlx-serve/README.md)** graduated to `32gb-36gb/` after `v26.12.1` fixed `#1445` (`84.4` Track B v2) and `#638` merged!)*

---

## 1. 8 GB Fanless Air: `Granite-4.2-3B` (`llama.cpp b12843`, 128K `q4_0` KV) & `Ornith-1.5-9B` Boundary

- **`Granite-4.2-3B` (`Q4_0`, 128K `q4_0` KV, `llama.cpp b12843`):** Passed `6/6` across 3 separate sessions (`32.5 / 63`, `34.2 / 65`, **`35.0 / 70`**, `3.80–4.69 GiB` RSS) + Track B **`71.9`** (`19/28`, `100%` LC, `0` truncs) + 15-minute fanless soak (`27.7 tok/s`, `28` turns, `0` errors, `11` empty visible turns).
  - **Why Experimental:** Not yet same-session `2/2`, and raw macOS memory telemetry showed **`+1.10 to +2.22 GiB` OS swap growth** during the `87K` context prefill on 8 GB RAM. Prefer our 5 `6/6 ×2` soaked recipes in [`recipes/8gb/`](../8gb/README.md).
- **`Ornith-1.5-9B` (`oMLX 0.8.4`, MLX 4-bit, `4.93 GB` weights):** Passed `4/6` (`load/chat/reasoning/tools`) at `32K + TQ4` KV on 8 GB M2 Air, then hit `[METAL] Insufficient Memory (kIOGPUCommandBufferCallbackErrorOutOfMemory)` on the `32K` context gate — hard 8 GB RAM boundary.

---

## 2. 16 GB Pre-M5 Macs: `Inkling-2-Mini-EXL3` (`TensorFold`)

- **Tested Hardware:** Apple M1 Pro 16 GB (`168.6 GB/s`, non-M5 GPU)
- **Weights:** `grant-ai/Inkling-2-Mini-EXL3@4817f55213852ac0d34f18c6d289dec8ddef07d2` (V1, `9.41 GiB`) & `@d3319e99` (V2 `2.67 bpw + DFlash2 r4`, `9.39 GiB`)
- **Measured Result:**
  - **Track B (V1, 28 tasks, `TensorFold 1.3.7` + opt-in margin patch, `--drafter none --thinking-budget 2048`):** **`93.8 / 100` (`26/28`)** — #3 highest intelligence of all runs on 16 GB M1 Pro (`100%` Math, `100%` 16–32K Recall, `87.5%` Coding, `87.5%` Tools, **lowest token usage at `797` avg tok/task**, `0` truncations!)
  - **Upstream `TensorFold@f38491ee` (`#5610` / `v1.3.8`) zero-patch auto-sizing check (V2):** Stock upstream now boots cleanly on 16 GB M1 Pro with **no local margin patch** (`6.7 tok/s` with `DFlash2 r4` at `9.69 GiB` RSS; `5.2 tok/s` plain at `9.22 GiB` RSS).
- **Why Experimental (not in `recipes/16gb/`):**
  1. On pre-M5 GPUs (`tensorUnits=false`), `TensorFold` dequantizes Block-FP8 dense/unembed weights into BF16, keeping sustained decode (`5.2–10.0 tok/s`) below our `15 tok/s` floor.
  2. For a 16 GB Mac that clears `15 tok/s` at 128K on `Inkling-2-Mini`, use our promoted **[`recipes/16gb/inkling-2-mini-ora/`](../16gb/inkling-2-mini-ora/README.md)** (`17.5 tok/s`, `6/6 ×2`, 15m soaked). On **M5 (NAX)** or **24 GB+ Macs**, see [`recipes/24gb/inkling-2-mini-exl3/`](../24gb/inkling-2-mini-exl3/README.md)!

---

## 3. 16 GB Macs: `mlx-serve 26.11.4` Raw-Speed Leaders (Awaiting `--default-thinking` Flag)

On 16 GB M1 Pro, `mlx-serve 26.11.4` delivered the **fastest raw MLX speeds at half the RSS (`2.57–2.76 GiB`)**:
- **`Nemotron-3.5-Bolt-E4B` MLX 4-bit:** **`51.6 tok/s`** decode (`+16.2%` vs `llama.cpp` `44.4`, `94.1 tok/s` PLD on tool turns) / `214` pref, `2.76 GiB` RSS (`1×128K`).
- **`Qwen3.5-9B` MLX 4-bit (`kv4 + PLD`):** **`35.8 tok/s`** (`+6.2%` vs `oMLX`, `+73.8%` vs `llama.cpp`) / `98` pref, `2.57 GiB` RSS (`1×128K`).
- **`Ornith-1.5-9B` MLX 4-bit (`kv8 + PLD`):** **`35.7 tok/s`** (`+9.5%` vs `oMLX`) / `98` pref (`+128%` vs `oMLX`), `2.67 GiB` RSS (`1×128K`).
- **Why Experimental:** `mlx-serve` defaulted `enable_thinking=false` when the client omitted `chat_template_kwargs` (tracked in `ddalcu/mlx-serve#1446`), missing the separate-reasoning gate (`5/6`). If your client explicitly sends `"chat_template_kwargs": {"enable_thinking": true}`, these run great today!

---

## 4. 48–64 GB+ / M5 Max: `Qwen4-35B-A3B` `--mlx-gguf` (`5/6`) & Uncensored Research Variants

- **`Qwen4-35B-A3B` (`mlx-serve 26.12.2 --mlx-gguf`, `UD-Q4_K_M`, 256K):** Passed `5/6` gates (`4,280 tok/s` prefill at `213,583` tokens, `100.8 tok/s` non-speculative decode, `39.01 GiB` wired, `0` swapouts), failing `reasoning` only (`thinking=false` on the GGUF template) and skipping external DFlash2 (`qwen4_exp` plugin does not yet expose `trunk_weight` layer capture). Use **[`Splash 1.7.6`](../48gb-64gb/qwen4-35b-a3b/README.md)** or **[`mlx-serve 26.12.2 oQ4e-mtp`](../48gb-64gb/qwen4-35b-a3b-mlx-serve/README.md)** for full `6/6` qualification.
- **`Qwen4-35B-A3B-Uncensored` (`AtomicChat AD-Q4_K_M` + `DFlash2`, `Splash 1.7.6`, 128K):** Verified `6/6 ×2` (`201.2 / 147.5` dec, `4,184 / 4,184` pref, `0` swapouts) and Track B v2 **`84.4`** (`19/24`, `0` truncs @ `292.1` short / `312.0` LC tok/s) — kept here for research/abliterated-comparison reference alongside our official `Qwen4-35B-A3B` (`93.8`) recipe.

---

## 5. 64 GB+ / M5 Max: `Laguna-S-2.1` (`oMLX 0.8.4`) & `Muse-Glimmer-30B` (`mlx-serve`)

- **`Laguna-S-2.1 oQ4e` + Poolside `DFlash` (4-bit quantized drafter, `oMLX 0.8.4`, `~62 GiB`):** `58.1 tok/s` Lab / `95.3` short / `811` pref, **`82.3` (`19/24`)** Track B v2 (`TB=3072`, `8.3 s` median task wall — `100%` Tools & 64K–110K LC). Held out of recommended because it scored `5/6` on strict Lab reasoning-parser extraction (`thinking_chars=0`).
- **`Muse-Glimmer-30B` (`ddalcu/Muse-Glimmer-30B-MLX-Serve-4bit`, `mlx-serve 26.11.4`, `~20 GiB`):** `33.0 tok/s` / `658` pref (`5/6`, `reasoning: False`).
- **16 GB M1 Pro `Flint-40B-A2.5B` (`UD-IQ2_XXS`, `llama.cpp`):** Screened at `3.1 tok/s` decode / `48.4` prefill (`10.35 GiB` RSS) — fits memory but well below the `15 tok/s` interactive floor on 16 GB.

---

## 6. Known Upstream Bugs We Caught (Do NOT Enable Yet!)

| Engine & Feature | Observed Behavior | Verified Safe Alternative |
| :--- | :--- | :--- |
| **`oMLX 0.8.4` `chunked_prefill: true` + `concurrent_priority: decode`** (2-client `Flash-Next`) | Cut 2-client contended short TTFT from `18.80 s → 2.10 s`, while dropping 1 of 3 recall needles on the preempted 56K prompt in a single-seed (`941`) test across both `balanced` and `decode` arms (not yet re-tested on `0.8.5`). | Use [`Flint-40B` (`llama.cpp -b 2048 -ub 2048`)](../48gb-64gb/flint-40b-a2.5b/README.md) (`2.90 s` TTFT, `3/3` recall). |
| **`oMLX 0.8.4` `qwen35_ane_prefill_enabled: true`** on 16 GB Macs | OOM'd at 106K context due to ANE compile buffers (`Ornith-1.5-9B`). | Keep `qwen35_ane_prefill_enabled: false`. |
| **`oMLX 0.8.4` `2×64K` with `max_tokens=65536`** on 16 GB | Hit a streaming speed-gate hang on `Ornith-9B` and `Bolt-E4B` (non-streaming Track B with explicit `max_tokens` ran cleanly). | Use `1×128K` on `Qwen3.5-9B` / `Bolt-E4B` or explicit `max_tokens` (`4096–8192`). |
