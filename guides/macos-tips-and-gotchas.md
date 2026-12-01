# macOS Tips, Memory Limits & Gotchas

Running local LLMs well on macOS comes down to a handful of platform behaviors that almost nobody tells beginners about. Here is everything we learned the hard way across 95+ hours of Apple Silicon testing.

---

## 1. Zero `sudo` Required: Understanding macOS's Default GPU Memory Cap

Apple Silicon uses **Unified Memory** shared between macOS (CPU) and Metal (GPU). By default (`iogpu.wired_limit_mb=0`), macOS caps how much memory Metal can wire to keep your desktop responsive:

| Mac Unified Memory | Typical Default Metal GPU Cap (`wired_limit_mb=0`) | Practical Rule of Thumb |
| :---: | :---: | :--- |
| **16 GB** | **~10.67 GiB** (~67%) | Keep `weights + KV cache + scratch ≤ 10.5 GiB` |
| **24 GB** | **~16–18 GiB** (~67–75%) | Comfortably fits 10–15 GiB weights + 128K–256K KV |
| **32 GB** | **~21.3–24 GiB** (~67–75%) | Fits most 24B–35B 4-bit MoEs and 27B dense models |
| **36 GB** | **~27 GiB** (~75%) | Extra headroom for 256K f16 KV caches |
| **48 GB** | **~36 GiB** (~75%) | Fits 40B Q8_0 / 74B compact / dual-slot 64K serving |
| **64 GB** | **~48 GiB** (~75%) | High-precision 40B–74B or multiple concurrent slots |
| **96 GB** | **~72–80 GiB** (~75–83%) | Fits 284B IQ2XXS models or massive contexts |
| **128 GB** | **~96–107.5 GiB** (~75–84%) | Fits 100B–320B MoEs (with SSD PLE/Engram/expert offload) |

**Every recommended recipe in this repo stays safely inside the default cap with `0.0 MiB` swap growth.**

To verify your Mac is at default settings (no `sudo` needed):
```bash
sysctl iogpu.wired_limit_mb
# Default output: iogpu.wired_limit_mb: 0
```

> **Advanced / Optional (`sudo`):** Power users on 128 GB+ Macs sometimes temporarily raise `iogpu.wired_limit_mb` (e.g., `sudo sysctl iogpu.wired_limit_mb=122880`) to keep 100% of a 320B model resident. We keep all recommended recipes `sudo`-free so your Mac never freezes or panics under memory pressure.

---

## 2. Avoid the iCloud Drive Eviction Trap

If Desktop & Documents sync with iCloud Drive is turned on, storing 10–100 GB model files under `~/Documents/` or `~/Desktop/` causes macOS (`bird` / `cloudd`) to chew CPU/network trying to upload them — and later **evict** them into `.icloud` stubs that crash your inference server!

**Fix:**
- Store all models outside iCloud-synced folders, e.g. `~/models/` (recommended), **or**
- If you must store them inside `~/Documents/`, name the directory with a `.nosync` suffix (e.g., `models.nosync/`) and optionally symlink `models -> models.nosync`.

---

## 3. Free SSD Headroom & Prefix Cache Sizing

- **Keep 20–35 GiB of internal SSD free** even after downloading your model so macOS virtual memory, Spotlight, and temporary buffers stay healthy.
- **Prefix Caching (`oMLX`):** On large 128K coding sessions (`Qwen3.8-Flash-Next`), an **`8 GB` hot RAM cache** is the measured sweet spot (**14.2× faster** warm 116K time-to-first-token: `44.66 s → 3.15 s`). If you restart your laptop or switch models frequently, **`4 GB` hot + `16 GB` write-through paged SSD cache** recovers a 119K context across a full process restart **8.1× faster** (`45.48 s → 5.61 s`).
- **NVMe SSD streaming:** Offloading sparse tables or 6% of a 320B MoE's experts to an Apple Silicon internal NVMe SSD works cleanly with zero swap, but keep an eye on TBW if you run 300B+ offloaded models 24/7 (our multi-day 320B GLM campaign streamed ~10 TB of reads).

---

## 4. Power, Thermals & Sleep (`caffeinate`)

- **Always benchmark and run long coding sessions on AC power.** Battery / Low Power Mode throttles GPU frequency and increases latency.
- **Prevent sleep during long agent runs or benchmarks:** Prefix your server or benchmark command with macOS's built-in `caffeinate`:
  ```bash
  caffeinate -i -s ./launch.sh
  ```
- **One server at a time:** Two local LLM servers fighting for Metal memory will trigger macOS swap thrashing or `kIOGPUCommandBufferCallbackErrorOutOfMemory`. *(The one tested exception is our 128 GB [`SpecVerify` dual-server recipe](../recipes/128gb/cortheon-test-time-scaling/README.md), which carefully budgets `9.4 GiB` + `~80 GiB` inside 128 GB.)*

---

## 5. Two Settings That Make or Break Quality

1. **Always set a Thinking Budget on reasoning models (`2,048–3,072` tokens):**
   - `llama.cpp`: `--reasoning-budget 2048` (or `3072`) `--reasoning-budget-message "Conclude thinking now and provide the final answer."`
   - `oMLX` (`model_settings.json`): `"thinking_budget_enabled": true, "thinking_budget_tokens": 3072` (use `2048` on 16 GB 9B models)
   - `TensorFold`: `--thinking-budget 3072`
   - Why? Uncapped `<think>` loops accounted for **~100% of failures** on our top models in Track B v2! Capping thinking raised scores by **+5 to +28 points** while cutting wall-clock latency **25–40%**.
2. **Use each model family's recommended sampling (don't blindly use `temperature=0`!):**
   - **Gemma 4:** `temperature=1.0, top_p=0.95, top_k=64` (greedy `T=0` caused circular thinking loops on 10/10 failures, dropping score `-21.8` points!).
   - **Qwen3.8 / Flash-Next / Flint:** `temperature=1.0, top_p=0.95, top_k=20` (for Qwen3.8-27B / Swift-1.5: `T=0.7, top_p=0.8, top_k=20`).
   - **Ornith-1.5:** `temperature=0.6, top_p=0.95, top_k=20, min_p=0.0`.
   - **Bonsai-2:** `temperature=1.0, top_p=0.95, top_k=20, presence_penalty=1.0`.
