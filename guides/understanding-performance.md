# Understanding Performance in Plain English

Local AI specs throw around jargon like `47.6 tok/s`, `169 tok/s prefill`, `128K context`, `Q4_0`, and `Track B = 96.9`. Here is what every number actually means in day-to-day use on your Mac.

---

## 1. Decode Speed (`tok/s`) — "How fast does it type?"

One **token** is roughly **¾ of an English word** (100 tokens ≈ 75 words). **Decode speed** is how quickly the model streams its answer back to you:

| Measured Speed | Words per Second | What It Feels Like in Everyday Use |
| :---: | :---: | :--- |
| **10–14 tok/s** | ~7–10 words/sec | Deliberate / slow — fine for background jobs, feels sluggish for live chat. *(Below our 15 tok/s recommended floor.)* |
| **15–25 tok/s** | ~11–19 words/sec | **Comfortable reading pace** — like watching a fast human typist. Great for careful coding or writing. |
| **30–55 tok/s** | ~22–41 words/sec | **Faster than you can read** — feels snappy and conversational, on par with cloud ChatGPT. |
| **60–120 tok/s** | ~45–90 words/sec | **Instant streaming** — full paragraphs appear in 1–3 seconds. |
| **140–290 tok/s** | ~105–215 words/sec | **Blink-and-it's-done** — multi-step coding agents and tool loops feel nearly instantaneous. |

---

## 2. Prefill Speed (`tok/s`) & TTFT — "How long do I wait before it starts typing?"

Before the model writes its first word, it has to **read your entire prompt** (called **prefill**). The wait before the first word appears is **TTFT (Time to First Token)**.

- **Short chat (1–2 paragraphs, ~500 tokens):** Nearly instant (`< 1–3 seconds`) on every recommended recipe.
- **Pasting a medium code module or 25-page PDF (~16,000 tokens):**
  - At `150 tok/s` prefill (typical 16 GB M1 Pro): **~1.5–2 minutes** cold wait.
  - At `300 tok/s` prefill (`LFM2.5-24B` on M1 Pro): **~50 seconds** cold wait.
  - At `2,000+ tok/s` prefill (M5 Max): **~8 seconds** cold wait!
- **With prefix caching enabled** (follow-up turns in the same conversation or project): wait drops **8×–14×** (e.g., from `45 seconds` down to `3.1 seconds` at 116K tokens on `Qwen3.8-Flash-Next`!).

---

## 3. Context Window (`64K`, `128K`, `256K`) — "How much can it remember at once?"

| Context Size | Approximate English Words | Equivalent Length |
| :---: | :---: | :--- |
| **32K** (`32,768`) | ~24,000 words | ~75 pages (a long technical spec or medium repo folder) |
| **64K** (`65,536`) | ~48,000 words | ~150 pages (a short book or several large source files) |
| **128K** (`131,072`) | ~96,000 words | ~300 pages (a full novel or substantial codebase) |
| **256K** (`262,144`) | ~192,000 words | ~600 pages (a huge repository or multi-document archive) |

*Note: Just because a model accepts 128K tokens doesn't mean it still pays attention at 100K! Every recommended recipe in this repo passed exact multi-needle recall at full 64K–256K context.*

---

## 4. Intelligence Score (`Track B` & `Track B v2`) — "How smart is it really?"

Public leaderboards almost always test **cloud-sized 16-bit weights**, not the quantized 2-bit/3-bit/4-bit files you actually run on a laptop.

We built two deterministic, offline test suites that grade the **exact local model** you run:
- **Track B (16 GB suite, 28 tasks):** 8 Python coding problems executed against hidden unit tests, 8 multi-turn OpenAI tool-calling tasks, 8 multi-step math/logic problems, and 4 long-context (16K–32K) synthesis tasks. Equal 25% weight per category (`0–100`).
- **Track B v2 (Frontier suite, 24 harder tasks):** Harder algorithmic/debugging Python tasks (checked with a Python AST anti-cheat grader), harder competition-style math/probability derivations, 6 multi-turn tool workflows, and 4 `64K–110K` multi-hop synthesis tasks.

**How to read scores in plain English:**
- **90–100:** Dependable daily-driver coding & reasoning partner.
- **80–89:** Strong generalist — handles everyday coding, tools, and long documents cleanly, with occasional misses on the hardest algorithmic edge cases.
- **65–79:** Great for fast drafting, summarization, structured tool routing, and quick Q&A — less reliable on tricky multi-file debugging.
- **< 65:** Best reserved for tiny ultra-fast helper/vision tasks (like `LFM3-VL-2B` at `110 tok/s`).

---

## 5. Multitasking Headroom — "Can I keep Chrome and VS Code open?"

Every recipe lists its **Peak Memory Footprint** alongside a plain-English multitasking badge:
- 🟢 **Plenty of room** (uses `< 50%` of your Mac's RAM) — run Chrome, Slack, VS Code, and Spotify comfortably alongside the model.
- 🟡 **Moderate headroom** (uses `50–70%` of your Mac's RAM) — normal browser + editor work feels smooth; avoid running Docker VMs or a second AI model simultaneously.
- 🟠 **Tight fit** (uses `70–85%` of your Mac's RAM) — close heavy browser tabs or video editors before loading for zero swap and maximum speed.

---

## 6. Scaling Speeds to *Your* Exact Mac (Air vs. Pro vs. Max vs. Ultra)

On Apple Silicon, **typing speed (`tok/s`) is primarily governed by memory bandwidth (GB/s)**, while **chip generation (`M1–M4` vs. `M5`)** governs prefill speed and which hardware accelerations (like M5 NAX INT8) work.

Use this table to estimate real-world speeds for any `16gb/` recipe (measured on **M1 Pro at 168.6 GB/s** measured / 200 GB/s nominal) or `24gb/`–`128gb/` recipe (measured on **M5 Max at 524.6 GB/s** measured):

| Apple Silicon Chip | Nominal Memory Bandwidth | Approx. Decode Speed vs. Our **M1 Pro** Baselines | Approx. Decode Speed vs. Our **M5 Max** Baselines | Special Hardware Notes |
| :--- | :---: | :---: | :---: | :--- |
| **M1** (Air / Mini / iMac) | 68 GB/s | ~0.35×–0.45× | ~0.12×–0.15× | Prefer small/MoE models (`LFM2.5-24B`, `Groot-19B Q4_0`, `LFM3-VL-2B`) |
| **M2 / M3** (Air / Base) | 100 GB/s | ~0.55×–0.65× | ~0.18×–0.22× | `Groot-19B Q4_0` still ~25–30 tok/s (faster than reading speed!) |
| **M4** (Air / Base / Mini) | 120 GB/s | ~0.65×–0.75× | ~0.22×–0.26× | Newer GPU avoids older M1/M2 ALU bottlenecks |
| **M5** (Base) | 153 GB/s | ~0.85×–0.95× | ~0.28×–0.32× | **Has M5 NAX!** Supports `A8` prefill & `TensorFold` Q8 NAX |
| **M1 Pro** *(measured)* | **200 GB/s** *(168.6 real)* | **1.00× (exact)** | ~0.32× | Watch the 2-bit ALU trap: prefer `Q4_0` over `Q2_K`/`Q3_K_M` |
| **M2 Pro** | 200 GB/s | ~1.00×–1.05× | ~0.32×–0.35× | Same bandwidth tier as M1 Pro with slightly stronger GPU compute |
| **M3 Pro** | 150 GB/s | ~0.75×–0.85× | ~0.26×–0.30× | Lower memory bus than M1/M2 Pro, faster prefill/compute |
| **M4 Pro** | 273 GB/s | **~1.35×–1.55×** | ~0.50×–0.55× | Huge jump for 24 GB / 48 GB Mac mini & MacBook Pro |
| **M5 Pro** | ~300+ GB/s | **~1.55×–1.75×** | ~0.55×–0.62× | **Has M5 NAX!** Fast prefill + great `24gb/`–`64gb/` sweet spot |
| **M1 / M2 / M3 Max (30–40c)** | 300–400 GB/s | ~1.6×–2.1× | ~0.55×–0.75× | Great for `32gb-36gb/` and `48gb-64gb/` recipes (skip M5-only `A8`) |
| **M4 Max (40c)** | 546 GB/s | ~2.7×–3.0× | ~0.95×–1.00× (decode) | Matches M5 Max bandwidth; slower prefill on non-NAX `A8` paths |
| **M5 Max (40c)** *(measured)* | **546 GB/s** *(524.6 real)* | ~2.8×–3.2× | **1.00× (exact)** | Full M5 NAX acceleration (`58.1 TFLOP/s` FP16 GEMM) |
| **M2 / M3 / M5 Ultra** | 800–1,000+ GB/s | ~4×–5× | ~1.4×–1.9× | Runs 220B–320B models 100% resident in RAM with headroom to spare |

Want your Mac's **exact** measured bandwidth instead of guessing? Run our 15-second hardware probe:
```bash
macos-llm-bench metal
```

---

## 7. Quick Glossary (No PhD Needed)

- **MoE (Mixture of Experts):** Models like `Groot-19B-A3B` (19B total, 3B active) or `Qwen3.8-Flash-Next` store a huge library of knowledge but only wake up a tiny fraction of weights per word — giving you **big-model smarts at tiny-model speeds**.
- **Quantization (`Q4_0`, `Q4_K_M`, `IQ2_XXS`, `EXL3`, `oQ4e`):** Compressing weights from 16-bit down to 2–4 bits so huge models fit in laptop memory. `4-bit` (`Q4_0`, `Q4_K_M`, `oQ4e`) is nearly lossless; `2-bit` works best when trained with **QAD** (Quantization-Aware Distillation) or sensitivity-aware **EXL3**.
- **Speculative Decoding (`MTP`, `DFlash2`, `DFly2`):** A tiny helper head guesses the next 1–6 tokens and the main model checks them in parallel — giving a **free +20% to +100% speedup** with zero quality loss (when hardware bandwidth allows).
- **Thinking Budget (`TB=2048` / `TB=3072` / `--reasoning-budget`):** Caps how long a reasoning model can ramble inside `<think>...</think>` before giving you the final answer. Consistently our #1 quality + speed boost!
