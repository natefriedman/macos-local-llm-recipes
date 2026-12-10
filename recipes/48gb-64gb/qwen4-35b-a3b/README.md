# Qwen4-35B-A3B (`Splash 1.8.0` `UD-Q4_K_M` + `DFlash2` · 128K / 256K NVFP4)

> **🚀 Fastest High-Intelligence `Qwen4-35B-A3B` (`164.4 tok/s` med 128K · `190.6 tok/s` med 256K NVFP4 · `317.7 tok/s` Track B · `48/48` & `32/32` Clean Soaks!)**  
> **Minimum Mac Memory:** `48GB–64GB` (`44.42 GiB` wired at 256K) · **Verification:** Measured on 128 GB M5 Max (`Splash 1.8.0` / `1.7.8` / `1.7.6` · `local-ai-registry #651`) · **Setup:** 🟡 Moderate (3 min · `Splash 1.8.0`)

---

## Plain-English Summary

Our **fastest text/coding high-intelligence model under 64 GB** — combining Unsloth's `UD-Q4_K_M` `Qwen4-35B-A3B` with `incoai/Qwen4-35B-A3B-DFlash2` and resident PLE (`--ple-memory off`) on **`Splash 1.8.0`**.

- **128K default (`int8` KV):** Qualified `6/6 ×2` at **`164.4 tok/s` median (`161.1–167.7`, `n=2`) decode / `4,373 tok/s` prefill**, passed a **15-minute soak cleanly (`48/48` valid visible turns = `100%`, `0` errors, `0.0 MiB` swap-out)**, and scored **`91.3` (`64/72`, `0` truncations)** on 3-seed Track B v2 at **`317.68 tok/s` short / `308.81 tok/s` long-context** (`TB=3072`).
- **256K (`--kv-format nvfp4`):** Qualified `6/6 ×2` at **`190.6 tok/s` median (`155.7–225.5`, `n=2`) decode / `4,072 tok/s` (`4,068–4,076`) prefill** and passed a **15-minute soak cleanly (`32/32` valid visible turns = `100%`, `0` errors, `0.0 MiB` swap-out)**.
- **Version history & honesty notes:** Prior `Splash 1.7.8` (`RadixArk DFlash2`) hit **`94.8` (`67/72`, `0` trunc)** 3-seed Track B and a clean **`45/45`** 15m soak (`153.6–155.7 / 4,056–4,103`), while `Splash 1.7.6` (`#651`) hit `162.1–213.9 / 4,200–4,251` (`n=2`) at 128K and `147.5 / 3,695` (`+16.2%` vs `#634` `126.9`, 1 run) + `222.9K` `kit_needle` PASS at 256K. Note that **`Splash 1.8.0` 128K `nvfp4` failed its 15m soak (`46/48` valid — 1 turn hit the 4,096-tok `<think>` cap)**, so `launch.sh` defaults to `int8` at 128K and enables `KV_FORMAT=nvfp4` cleanly for 256K.

*(Need native **Vision** on `Qwen4-35B-A3B`? See [`qwen4-35b-a3b-omlx`](../qwen4-35b-a3b-omlx/README.md) for 128K Vision + `93.4` 3-seed Track B or [`qwen4-35b-a3b-mlx-serve`](../qwen4-35b-a3b-mlx-serve/README.md) for 256K Vision.)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`164.4 tok/s` med 128K / `190.6 tok/s` med 256K NVFP4 Lab; **`317.7 tok/s`** real-world Track B v2 on M5 Max!) |
| **Context Memory** | `128K` default (`int8` KV, ~300 pages) or `MAX_CONTEXT=256K KV_FORMAT=nvfp4` (~600 pages) |
| **Multitasking Headroom** | 🟡 Comfortable on 64 GB (`44.42 GiB` peak wired at 256K); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~33.5 GiB` (`32.76 GiB` model + `~0.75 GiB` DFlash2 drafter) |
| **Vision (Images)** | ❌ Text / Code / Tools only (for Vision, use [`qwen4-35b-a3b-omlx`](../qwen4-35b-a3b-omlx/README.md) or [`qwen4-35b-a3b-mlx-serve`](../qwen4-35b-a3b-mlx-serve/README.md)) |
| **Chip Compatibility** | Built for Apple Silicon **M3+ / M5 (NAX)** (`macOS 26.4+` Splash bundle). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`Splash 1.8.0`)
Follow [`engines/splash.md`](../../../engines/splash.md) to install **`Splash 1.8.0`** (takes ~2 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download unsloth/Qwen4-35B-A3B-GGUF \
  UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf \
  UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf \
  --revision 85a51187d937d87d799be9a10fa30732ee31432c \
  --local-dir ~/models/qwen4-35b-a3b-ud-q4km

hf download incoai/Qwen4-35B-A3B-DFlash2 \
  --revision c5a9152602aa9af9165e518f1df3aa09688217fe \
  --local-dir ~/models/incoai-Qwen4-35B-A3B-DFlash2
```

### 3. Launch the Local Server
```bash
# Default 128K int8 KV (48/48 clean 15m soak, 317.7 tok/s Track B):
./launch.sh

# Or full 256K context with NVFP4 KV (155.7–225.5 tok/s Lab, 32/32 clean 15m soak):
MAX_CONTEXT=256K KV_FORMAT=nvfp4 ./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `local/qwen4-35b-a3b`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Splash Build & Config | 6-Gate Lab (`dec / pref`, `n`) | 15-Min Soak (Valid Visible) | 3-Seed Track B v2 (`TB=3072`) | Swap-Out |
| :--- | :---: | :---: | :---: | :---: |
| **`Splash 1.8.0` 128K `int8`** (`incoai` DF2) *(default)* | **`164.4` med (`161.1–167.7`) / `4,373`** (`n=2`) | **PASS (`48/48` = `100%`)** | **`91.3` (`64/72`, `0` trunc)** @ `317.68 / 308.81` | **`0.0 MiB`** |
| **`Splash 1.8.0` 256K `nvfp4`** (`incoai` DF2) | **`190.6` med (`155.7–225.5`) / `4,072`** (`n=2`) | **PASS (`32/32` = `100%`)** | — *(128K `nvfp4`: `90.6`, `63/72` @ `319.92 / 326.12`)* | **`0.0 MiB`** |
| **`Splash 1.8.0` 128K `nvfp4`** (`incoai` DF2) | `158.0` med (`152.7–163.2`) / `4,217` (`n=2`) | **FAIL (`46/48`, 1 `<think>`-cap empty turn)** | `90.6` (`63/72`, `0` trunc) @ `319.92 / 326.12` | **`0.0 MiB`** |
| **`Splash 1.7.8` 128K `int8`** (`RadixArk` DF2) | `154.7` med (`153.6–155.7`) / `4,080` (`n=2`) | **PASS (`45/45` = `100%`)** | **`94.8` (`67/72`, `0` trunc)** @ `311.77 / 311.19` | **`0.0 MiB`** |
| **`Splash 1.7.6` 128K / 256K** (`RadixArk` DF2, [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) | 128K: `162.1–213.9 / 4,200–4,251` (`n=2`) · 256K: `147.5 / 3,695` (`222.9K` needle) | Partial (`36/48`, harness 1,536-tok cap) | `93.8` (`22/24`, single-seed) @ `316.17 / 306.39` | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `--draft-model` (`incoai/Qwen4-35B-A3B-DFlash2`): speculative DFlash2 drafting sustains `>308 tok/s` decode across both short and long-context coding/math workloads.
- `--ple-memory off`: keeps Qwen4's Per-Layer Embeddings resident in unified memory instead of paging from disk, preventing decode stalls.
- `--kv-format nvfp4` (at `256K`): keeps full 256K context fast (`155.7–225.5 tok/s`, `32/32` clean soak, `0.0 MiB` swap-out).

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `unsloth/Qwen4-35B-A3B-GGUF` | `85a51187d937d87d799be9a10fa30732ee31432c` | `UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf`, `00002-of-00002.gguf` |
| `incoai/Qwen4-35B-A3B-DFlash2` | `c5a9152602aa9af9165e518f1df3aa09688217fe` | Full repo directory |
| `RadixArk/Qwen4-35B-A3B-Dflash2` *(for `1.7.6` / `1.7.8`)* | `cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
