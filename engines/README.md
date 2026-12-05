# Native macOS Inference Engines

We benchmarked **6 native Apple Silicon engine families**. You do **not** need to install all six — just install the engine used by the recipe you pick!

## At-a-Glance Comparison

| Engine | Setup Difficulty | Built-In Browser UI? | Pinned Version(s) | Best Used For |
| :--- | :---: | :---: | :--- | :--- |
| **[llama.cpp](llama-cpp.md)** | 🟢 **Easy** (1–2 min) | ✅ Yes (`localhost:8080`) | `b12843` / `b12600` (or Homebrew) | **Best starting point for beginners & 16 GB Macs** (`Groot-19B`, `LFM2.5-24B`, `Gemma 4`, `Ornith-35B`, `Flint-40B`, `Welp-35B`, `Qwen3.8-27B-Pi`, `Nemotron-Bolt-74B`) |
| **[oMLX](omlx.md)** | 🟡 **Moderate** (3 min) | ✅ Optional (`--headless` off) | **`0.8.0`** & **`0.8.4`** *(per-recipe pins)* | **128 GB flagship daily drivers & prefix caching** (`Qwen3.8-Flash-Next`, `HY-4.0-Flash 220B`, `GLM-5.3-Flash 320B`, `Swift-1.5-27B`, `Qwen3.8-27B`, `Gemma 4 26B`, 16 GB `Qwen3.5-9B` & `Ornith-9B`) |
| **[mlx-serve](mlx-serve.md)** | 🟡 **Moderate** (2 min) | ❌ API server | `v26.12.2` / `v26.12.1` / `v26.11.4` | **256K `Qwen4-35B-A3B` Vision (`4,131 tok/s` pref), fastest `Gemma 4 26B` (`130.9 tok/s`, `84.4` Track B), resident 284B `DeepSeek-V4-Flash`, & `LFM2.5-24B 6-bit`** |
| **[Splash](splash.md)** | 🟡 **Moderate** (2 min) | ✅ Optional (`--no-webui` off) | `v1.7.6` | **#1 `Qwen4-35B-A3B` decode (`213.9 tok/s` 128K / `147.5` 256K; `93.8` Track B v2 @ `316 tok/s` with `DFlash2`)** |
| **[TensorFold](tensorfold.md)** | 🔴 **Advanced** (5–10 min, Zig build) | ❌ API server | `1.3.7` (`inkling2-exl3` branch) | **All-time M5 Max speed (`Nemotron-3.5-Lightning` 288.9 tok/s) & 9.4 GiB `Inkling-2-Mini EXL3` (`145.7–180.3 tok/s`, `n=8` concurrency king)** |
| **[Slotstream](slotstream.md)** | 🟡 **Moderate** (3 min) | ❌ API server | `v0.2.28` | Lookahead Slotpack baseline reference for `Qwen3.8-Flash-Next` |

## Which Engine Should a Beginner Install First?

- **On a 16 GB Mac:** Install **[llama.cpp](llama-cpp.md)** — it runs our #1, #2, #3, and #4 overall 16 GB champions with zero Python setup and gives you a built-in ChatGPT-style browser UI immediately.
- **On a 128 GB Mac:** Install **[oMLX (`0.8.0` and/or `0.8.4`)](omlx.md)** for `Qwen3.8-Flash-Next` and `HY-4.0-Flash`, plus **[llama.cpp](llama-cpp.md)** for GGUF models like `Ornith-1.5-35B` and `Flint-40B`.
