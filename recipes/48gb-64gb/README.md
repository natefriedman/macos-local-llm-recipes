# 48 GB – 64 GB Mac Recipes (Apple Silicon M1–M5)

**Default macOS Metal GPU Budget:** `~36 GiB` (48 GB Mac) · `~48 GiB` (64 GB Mac) (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Provenance Note:** Recipes in this folder were **physically measured on a 128 GB Apple M5 Max** (`524.6 GB/s` bandwidth). With 48–64 GB of unified memory, you can run **every recipe in [`16gb/`](../16gb/README.md), [`24gb/`](../24gb/README.md), and [`32gb-36gb/`](../32gb-36gb/README.md)** at full `256K` uncompressed `f16` KV *plus* large RAM prefix caches (`8 GB` hot cache), AND unlock **40B–74B models**, **`Q8_0` near-lossless quantization**, and **responsive 2-client concurrent serving**!

---

## Pick Your 48–64 GB Exclusive Recipe

| If You Want... | Pick This Recipe | Setup | M5 Max Measured Speed | Frontier Intelligence (Track B v2) | Why 48–64 GB Shines Here |
| :--- | :--- | :---: | :--- | :---: | :--- |
| 🚀 **#1 Fast High-Intelligence Qwen4 (`162.1–213.9 tok/s`)** | **[Qwen4-35B-A3B (`Splash 1.7.6` `UD-Q4_K_M` + `DFlash2`)](qwen4-35b-a3b/README.md)** | 🟡 Moderate (`Splash`) | **`162.1–213.9 / 4,200–4,251`** (128K, 2 passes) · **`147.5 / 3,695`** (256K) | **`93.8`** (`22/24` @ **`316 tok/s`**) | #1 M5 Max Qwen4 decode (matched 256K: `+16.2%` vs `#634` `126.9`, 1 run; `44.42 GiB` wired, `0` swap-out · [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) |
| 🖼️ **Fastest Mac 256K Prefill + Native Vision (`Qwen4`)** | **[Qwen4-35B-A3B (`mlx-serve 26.12.2` `oQ4e-mtp`)](qwen4-35b-a3b-mlx-serve/README.md)** | 🟡 Moderate (`mlx-serve`) | **`134.5 / 4,131`** (256K) · `155.2` (128K) | **`90.6`** (`21/24`, `RB=3072`) | Fastest Mac 256K prefill (`+13.5%` vs `oMLX 0.8.5` on exact same weights) with native Vision (`46.97 GiB` wired, `0.0 MiB` swap-out · [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) |
| ⚡ **Fastest Mac 128K Qwen4 Prefill + 3-Seed `92.7` (`oMLX`)** | **[Qwen4-35B-A3B (`oMLX 0.8.5` `oQ4e-mtp`)](qwen4-35b-a3b-omlx/README.md)** | 🟡 Moderate (`oMLX 0.8.5`) | **`135.7–148.1 / 4,702–5,367`** (128K, `n=2`) | **`92.7`** (**3-seed `65/72`**, `TB=3072`) | Fastest observed M5 Max 128K Qwen4 prefill with INT8 A8 + Lightning MTP + native Vision (`45.79 GiB` wired, `0.0 MiB` swap-out) |
| 🏆 **Best Interactive 2-Client Server (`#1 Global`)** | **[Flint-40B-A2.5B (`Q4_K_M` & `Q8_0`, `2×64K`)](flint-40b-a2.5b/README.md)** | 🟢 Easy (`llama.cpp`) | **`115.2 tok/s`** (`b12843`) · **`98.4 tok/s`** (`Q8_0`) | `81.2` (`20/24`, `RB=3072`) | **`2.90 s`** interactive TTFT while another client prefills 56K (`10.5×` lower than default) + `Q8_0` near-lossless option (`~40 GiB`) |
| 🧩 **74B Hybrid Architecture at 256K** | **[Nemotron-3.5-Bolt-74B-A9B (`24GB`, `256K`)](nemotron-3.5-bolt-74b-a9b/README.md)** | 🟢 Easy (`llama.cpp`) | **`55.8 tok/s`** dec / **`685`** pref (`b12843`) | **`80.2`** (`18/24`, uncapped) | **+2.85× decode & +3.57× prefill** on `llama.cpp b12843` Metal (`6/6 ×2`, `0.0 MiB` swap-out) |

### Also Top Picks for 48–64 GB Macs (from `24gb/` & `32gb-36gb/`)
- **Highest overall intelligence under 64 GB:** [`Inkling-2-Mini 4-bit (oMLX)`](../32gb-36gb/inkling-2-mini-4bit/README.md) (`92.7` Track B v2), [`Groot-19B Q4_K_M`](../24gb/groot-19b-a3b-q4km/README.md) (`143.2 tok/s` `b12843`, `91.3` 3-seed), [`Qwen3.8-27B-Pi`](../32gb-36gb/qwen3.8-27b-pi/README.md) (`90.6`), and [`Inkling-2-Mini EXL3`](../24gb/inkling-2-mini-exl3/README.md) (`90.3` 3-seed + `375.6 tok/s` `n=8` aggregate!).
- **Fastest raw speed:** [`Nemotron-3.5-Lightning-30B`](../32gb-36gb/nemotron-3.5-lightning-30b/README.md) (`288.9 tok/s` Lab) and [`Ornith-1.5-35B-A3B`](../32gb-36gb/ornith-1.5-35b-a3b-q4km/README.md) (`145.9 tok/s` Lab on `b12843`).
- **Multi-user / coding-IDE tip on 48–64 GB:** With `~16–30 GiB` of spare RAM beyond a 16–20 GiB model, enable an **`8 GB` hot prefix cache** on `oMLX` (`--hot-cache-max-size 8GB`) or run **`--parallel 4`–`8`** on `TensorFold` for parallel agent tools!
