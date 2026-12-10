# 48 GB – 64 GB Mac Recipes (Apple Silicon M1–M5)

**Default macOS Metal GPU Budget:** `~36 GiB` (48 GB Mac) · `~48 GiB` (64 GB Mac) (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Provenance Note:** Recipes in this folder were **physically measured on a 128 GB Apple M5 Max** (`524.6 GB/s` bandwidth). With 48–64 GB of unified memory, you can run **every recipe in [`16gb/`](../16gb/README.md), [`24gb/`](../24gb/README.md), and [`32gb-36gb/`](../32gb-36gb/README.md)** at full `256K` uncompressed `f16` KV *plus* large RAM prefix caches (`8 GB` hot cache), AND unlock **40B–74B models**, **`Q8_0` near-lossless quantization**, and **responsive 2-client concurrent serving**!

---

## Pick Your 48–64 GB Exclusive Recipe

| If You Want... | Pick This Recipe | Setup | M5 Max Measured Speed | Frontier Intelligence (Track B v2) | Why 48–64 GB Shines Here |
| :--- | :--- | :---: | :--- | :---: | :--- |
| 🚀 **#1 Fast High-Intelligence Qwen4 (`Splash 1.8.0` · `317.7 tok/s` Track B)** | **[Qwen4-35B-A3B (`Splash 1.8.0` `UD-Q4_K_M` + `DFlash2`)](qwen4-35b-a3b/README.md)** | 🟡 Moderate (`Splash 1.8.0`) | **`164.4` med (`161.1–167.7`) / `4,373`** (128K `int8`) · **`190.6` med (`155.7–225.5`)** (256K `nvfp4`) | **`91.3`** (`64/72` `1.8.0` @ `317.7`) · **`94.8`** (`67/72` `1.7.8`) | Clean 15m soaks at 128K (`48/48`) & 256K `nvfp4` (`32/32`), `0.0 MiB` swap-out (`1.7.6` `#651` `213.9` peak) |
| ⚡ **Fastest Mac 128K Prefill + 3-Seed `93.4` + Vision (`oMLX`)** | **[Qwen4-35B-A3B (`oMLX 0.8.5` / `0.8.6rc1` `oQ4e-mtp`)](qwen4-35b-a3b-omlx/README.md)** | 🟡 Moderate (`oMLX 0.8.5+`) | **`169.2` med (`152.0–186.4`) / `5,593`** (`1207` MTP) · **`6,056` (`5,970–6,142`)** pref (`0.8.6rc1` DF2) | **`93.4`** (**3-seed `66/72`**, `TB=3072`) | Highest `oMLX` 3-seed AST + fastest 128K prefill + native Vision + clean soaks (`48/48` & `56/56`, `0.0 MiB` swap) |
| 🖼️ **Fastest Mac 256K Prefill + Native Vision (`mlx-serve`)** | **[Qwen4-35B-A3B (`mlx-serve 26.12.2` `1207` MTP)](qwen4-35b-a3b-mlx-serve/README.md)** | 🟡 Moderate (`mlx-serve`) | **`168.3` med (`150.5–186.0`) / `4,644` (`4,593–4,694`)** (256K, `n=2`) | **`90.6`** (`21/24`, `RB=3072`, prior MTP) | Fastest 256K prefill with native Vision + clean `33/33` soak + `222.9K` needle (`0.0 MiB` swap-out · [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) |
| 🏆 **Best Interactive 2-Client Server (`#1 Global`)** | **[Flint-40B-A2.5B (`Q4_K_M` & `Q8_0`, `2×64K`)](flint-40b-a2.5b/README.md)** | 🟢 Easy (`llama.cpp`) | **`115.2 tok/s`** (`b12843`) · **`98.4 tok/s`** (`Q8_0`) | `81.2` (`20/24`, `RB=3072`) | **`2.90 s`** interactive TTFT while another client prefills 56K (`10.5×` lower than default) + `Q8_0` near-lossless option (`~40 GiB`) |
| 🧩 **74B Hybrid Architecture at 256K (`90.3` 3-Seed)** | **[Nemotron-3.5-Bolt-74B-A9B (`24GB`, `RB=3072`, `256K`)](nemotron-3.5-bolt-74b-a9b/README.md)** | 🟢 Easy (`llama.cpp`) | **`55.5` med (`55.1–55.8`) / `675` (`664–685`)** (`b12843`) | **`90.3`** (**3-seed `63/72`**, `RB=3072`) | **+2.85× decode & +3.57× prefill** on `b12843` Metal + clean **`6/6` 15m soak** (`0.0 MiB` swap-out) |

### Also Top Picks for 48–64 GB Macs (from `24gb/` & `32gb-36gb/`)
- **Highest overall intelligence under 64 GB:** [`Inkling-2-Mini EXL3 V2`](../24gb/inkling-2-mini-exl3/README.md) (`92.0` 3-seed `65/72`, `0` trunc, `9.4 GiB`), [`Inkling-2-Mini 4-bit (oMLX)`](../32gb-36gb/inkling-2-mini-4bit/README.md) (`92.7` single-seed `22/24`), [`Groot-19B Q4_K_M`](../24gb/groot-19b-a3b-q4km/README.md) (`143.2 tok/s` `b12843`, `91.3` 3-seed `64/72`), and [`Qwen3.8-27B-Pi`](../32gb-36gb/qwen3.8-27b-pi/README.md) (`90.6`).
- **Fastest raw speed:** [`Nemotron-3.5-Lightning-30B`](../32gb-36gb/nemotron-3.5-lightning-30b/README.md) (`307.1 tok/s` peak / `266.2` med on `TensorFold 1.4.2`) and [`Ornith-1.5-35B-A3B`](../32gb-36gb/ornith-1.5-35b-a3b-q4km/README.md) (`145.9 tok/s` Lab on `b12843`).
- **Multi-user / coding-IDE tip on 48–64 GB:** With `~16–30 GiB` of spare RAM beyond a 16–20 GiB model, enable an **`8 GB` hot prefix cache** on `oMLX` (`--hot-cache-max-size 8GB`) or run **`--parallel 4`–`8`** on `TensorFold` for parallel agent tools!
