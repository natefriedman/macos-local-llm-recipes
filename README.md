# macOS Local LLM Recipes

**Best-in-class, reproducible local AI configurations for Apple Silicon Macs — organized by unified memory, explained in plain English, and backed by a standalone benchmark suite.**

Every recommended recipe in this repository runs on **out-of-the-box macOS** (default GPU memory limits, **zero `sudo` tweaks**, zero kernel hacks) and has been empirically verified for real-world coding, math, tool calling, long-context recall (32K–256K), sustained stability, and typing speed.

- **Interactive Lookup:** Open **[`docs/index.html`](docs/index.html)** *(live at [natefriedman.github.io/macos-local-llm-recipes](https://natefriedman.github.io/macos-local-llm-recipes/), or machine-readable [`docs/records.json`](docs/records.json))* to filter all **40 verified recipes** by Mac RAM, engine, zero-swap status, and 4 honest badges.
- **Test Your Current Setup (Read-Only):** Already running Ollama, LM Studio, `llama.app`, `oMLX`, or `llama.cpp`? Run `macos-llm-bench check` (zero server launches, zero model-code execution) to inspect visible answers, first-visible-token latency, tools, speed, and `vm_stat` swap-out bytes.
- **10-User Clean-Install Verification:** Follow **[`docs/pilot-protocol.md`](docs/pilot-protocol.md)** to verify clean-install setup and submit a performance receipt from your Mac.

---

## Start Here: How Much Memory Does Your Mac Have?

Not sure? Click the **Apple menu (``)** in the top-left corner of your screen → **About This Mac**, and check two lines: **Memory** (e.g., `16 GB`) and **Chip** (e.g., `Apple M1 Pro`, `Apple M4`, `Apple M5 Max`).

Then click your memory tier below *(Macs with more memory can also run everything in smaller folders)*:

| Your Mac's Memory | Default GPU Budget* | Recommended Starting Model | What It Feels Like (Plain English) | Verification Basis |
| :--- | :---: | :--- | :--- | :--- |
| **[8 GB](recipes/8gb/README.md)** | ~5.3 GiB | **[LFM3-1.7B (`QAD-Q4_0`)](recipes/8gb/lfm3-1.7b/README.md)** · **[LFM2.5-8B-A1B](recipes/8gb/lfm2.5-8b-a1b/README.md)** · **[Bonsai-2-9B](recipes/8gb/bonsai-2-9b/README.md)** | All 5 recipes verified `6/6 ×2` (`69–73 tok/s` LFM, `87.5` Track B in `2.08 GiB` RSS, `oMLX` Bolt-E4B & 9B Bonsai; full swap-out & visible-reply soak receipts included) | **Physically measured** on fanless 8 GB M2 Air (merged in [`#637`](https://github.com/sybil-solutions/local-ai-registry/pull/637)) |
| **[16 GB](recipes/16gb/README.md)** | ~10.7 GiB | **[Groot-19B-A3B (`Q4_0`)](recipes/16gb/groot-19b-a3b/README.md)** · **[Qwen4-35B-A3B (`UD-IQ1_S`)](recipes/16gb/qwen4-35b-a3b/README.md)** · **[Inkling-2-Mini-Ora](recipes/16gb/inkling-2-mini-ora/README.md)** | Faster than reading (`47.6 tok/s` Groot `28/28`), plus **128K `Qwen4-35B-A3B` (`32.0 tok/s`, `88.6` 3-seed, `17/17` soak, `0.0 MiB` swap)**, `oMLX` Bolt-E4B, & 128K Inkling-Ora | **Physically measured** on 16 GB M1 Pro (13 recipes; core merged in [`#579`](https://github.com/sybil-solutions/local-ai-registry/pull/579)) |
| **[24 GB](recipes/24gb/README.md)** | ~16–18 GiB | **[Inkling-2-Mini EXL3 (`V2`)](recipes/24gb/inkling-2-mini-exl3/README.md)** or **[Groot-19B (`Q4_K_M`)](recipes/24gb/groot-19b-a3b-q4km/README.md)** | Instant streaming (`105.9–165.0 tok/s` EXL3 V2 `92.0` 3-seed `65/72`, or `143.2 tok/s` Groot `91.3` 3-seed, 256K context) | Measured on 128 GB M5 Max · Fits 24 GB+ (merged in [`#638`](https://github.com/sybil-solutions/local-ai-registry/pull/638) / [`#654`](https://github.com/sybil-solutions/local-ai-registry/pull/654)) |
| **[32–36 GB](recipes/32gb-36gb/README.md)** | ~21–27 GiB | **[Inkling-2-Mini 4-bit](recipes/32gb-36gb/inkling-2-mini-4bit/README.md)** · **[Gemma 4 26B (`mlx-serve`)](recipes/32gb-36gb/gemma-4-26b-a4b-mlx-serve/README.md)** · **[Lightning-30B (`TF 1.4.2`)](recipes/32gb-36gb/nemotron-3.5-lightning-30b/README.md)** | Full 4-bit/6-bit 24B–35B champions — `130.9 tok/s` multimodal Gemma 4 (`84.4` Track B) up to **`307.1 tok/s` peak (`266.2` med) Lightning-30B** on prebuilt `TensorFold 1.4.2` | Measured on 128 GB M5 Max · Fits 32–36 GB+ (merged in [`#638`](https://github.com/sybil-solutions/local-ai-registry/pull/638)) |
| **[48–64 GB](recipes/48gb-64gb/README.md)** | ~36–48 GiB | **[Qwen4-35B-A3B (`Splash 1.8.0` / `oMLX` / `mlx-serve`)](recipes/48gb-64gb/qwen4-35b-a3b/README.md)** · **[Bolt-74B (`RB=3072`)](recipes/48gb-64gb/nemotron-3.5-bolt-74b-a9b/README.md)** · **[Flint-40B](recipes/48gb-64gb/flint-40b-a2.5b/README.md)** | **`Splash 1.8.0` Qwen4 (`317.7 tok/s` Track B, `48/48` & `32/32` 256K NVFP4 soaks)**, **`oMLX` `93.4` 3-seed / `6,142` pref + Vision**, `mlx-serve` `150.5–186.0` 256K Vision, & **`90.3` 3-seed Bolt-74B (`6/6` soak)** | Measured on 128 GB M5 Max · Fits 48–64 GB+ ([`#638`](https://github.com/sybil-solutions/local-ai-registry/pull/638) / [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) |
| **[128 GB+](recipes/128gb/README.md)** | ~96–107.5 GiB | **[Qwen3.8-Flash-Next (`oQ4e`)](recipes/128gb/qwen3.8-flash-next/README.md)** · **[HY-4.0-Flash 220B](recipes/128gb/hy-4.0-flash-220b/README.md)** · **[Cortheon Scaling](recipes/128gb/cortheon-test-time-scaling/README.md)** | Flagship 100B–320B daily drivers (`96.9` Track B v2, `30/30` Flash-Next & `28/30` Qwen4 AIME 2025, `26/32` LiveCodeBench v6 Hard) faster than cloud chat | **Physically measured** on 128 GB M5 Max (merged in [`#568`](https://github.com/sybil-solutions/local-ai-registry/pull/568) / [`#577`](https://github.com/sybil-solutions/local-ai-registry/pull/577)) |
| **[Experimental](recipes/experimental/README.md)** | Varies | Notable caveated / patched / single-pass setups | Clearly separated from recommended daily drivers | Full caveats documented |

*\*Out of the box (`iogpu.wired_limit_mb=0`), macOS reserves roughly 25–33% of unified memory for the OS and apps. Every recipe in these folders stays safely inside that default limit.*

---

## New to Local AI? Read This in 60 Seconds

- **Zero to chatting in 5 minutes:** Follow the **[Getting Started Guide](guides/getting-started.md)** — install `llama.cpp` with Homebrew, download one pinned model, run one command, and open `http://localhost:8080` in Safari or Chrome to chat immediately (no extra apps required).
- **What do the benchmark numbers actually *feel* like?**
  - **15–25 tok/s** (~11–19 words/sec): Steady reading pace — comfortable for thoughtful coding & writing.
  - **30–55 tok/s** (~22–41 words/sec): **Faster than you can read** — feels as snappy as cloud ChatGPT.
  - **60–120 tok/s** (~45–90 words/sec): Instantaneous streaming — paragraphs appear almost immediately.
  - **140–290 tok/s** (~105–215 words/sec): Blink-and-it's-done — ideal for multi-step coding agents.
  - **Context window (`64K / 128K / 256K`):** How much conversation, code, or PDF text fits in working memory at once (`64K` ≈ 150 book pages · `128K` ≈ 300 pages · `256K` ≈ 600 pages).
  - See **[Understanding Performance](guides/understanding-performance.md)** for Air vs. Pro vs. Max chip scaling, wait-time expectations, and multitasking headroom.

---

## Navigation Map

| Section | What You'll Find |
| :--- | :--- |
| **[`guides/`](guides/getting-started.md)** | [Getting Started](guides/getting-started.md) · [Understanding Performance](guides/understanding-performance.md) · [macOS Tips & Gotchas](guides/macos-tips-and-gotchas.md) · [Connecting Apps (Cursor, Claude Code, Open WebUI)](guides/connecting-apps.md) · [Top Empirical Findings & Anti-Patterns](guides/findings-and-anti-patterns.md) |
| **[`engines/`](engines/README.md)** | Pinned macOS installation & tuning guides for [llama.cpp](engines/llama-cpp.md), [oMLX](engines/omlx.md), [mlx-serve](engines/mlx-serve.md), [Splash](engines/splash.md), [TensorFold](engines/tensorfold.md), and [Slotstream](engines/slotstream.md) |
| **[`recipes/`](recipes/16gb/README.md)** | Memory-organized folders (`8gb/`, `16gb/`, `24gb/`, `32gb-36gb/`, `48gb-64gb/`, `128gb/`, `experimental/`), each with plain-English quickstarts, copy-paste `launch.sh` scripts, machine-readable `recipe.json` pins, and deep technical evidence |
| **[`benchmarks/`](benchmarks/README.md)** | Standalone Python CLI (`macos-llm-bench`) to benchmark *your own Mac*: Metal hardware roofline probe, 6-gate readiness check, Track B (16 GB) & Track B v2 (Frontier) hard intelligence suites, endurance soak + swap monitor, concurrency/TTFT probe, and Cortheon runner |

---

## Why Trust These Recipes?

Most online local-LLM benchmarks show a single short prompt screenshot without verifying whether tool calling, separate thinking blocks, or 128K context actually work — or whether quantization quietly broke coding accuracy.

Our recommendations come from **100+ hours of dedicated Apple Silicon benchmarking** across **40 verified recipes** and **6 native macOS engines** on three physically measured laptops (**8 GB Apple M2 MacBook Air**, **16 GB Apple M1 Pro**, and **128 GB Apple M5 Max**) — with **5 upstream `sybil-solutions/local-ai-registry` PRs merged ([`#568`](https://github.com/sybil-solutions/local-ai-registry/pull/568), [`#577`](https://github.com/sybil-solutions/local-ai-registry/pull/577), [`#579`](https://github.com/sybil-solutions/local-ai-registry/pull/579), [`#637`](https://github.com/sybil-solutions/local-ai-registry/pull/637), [`#638`](https://github.com/sybil-solutions/local-ai-registry/pull/638))**:

1. **Every core recipe passes 6 strict readiness gates:** clean server boot, clean chat completion, separate reasoning extraction, multi-turn OpenAI tool calling, 64K–256K long-context needle recall (32K+ on 8 GB), and sustained decode ≥ 15 tok/s.
2. **Real intelligence testing (`Track B` & `Track B v2`):** Deterministic, offline suites executing model-generated Python inside fail-closed macOS `sandbox-exec` workers against hidden unit tests (with an AST anti-cheat grader), exact multi-step math/logic, multi-turn tool workflows, and 16K–110K multi-hop synthesis.
3. **Endurance & real-world stress:** 15–28 minute continuous stability soaks tracking `vm_stat` swap-out bytes and valid visible-answer counts separately from HTTP error counts, 2-client / 8-client interactive latency tests, and persistent SSD prefix-cache restart recovery.
4. **Biggest single discovery — cap `<think>` tokens:** Across 13 paired capped-vs-uncapped runs on 16 GB & 128 GB Macs, capping `<think>` at `2,048–3,072` tokens fixed `36` broken completions vs. `11` regressions (`exact McNemar p = 0.00035`) while cutting total wall-clock time in all `13/13` pairs (`median -28%`) — and fixed the same reasoning-cap burnout on both local 16 GB `Qwen4-35B` (`12/15 → 17/17` soak) and Cloud Gemini 4 controls (`2/6 → 6/6`).

Read the full engineering breakdown in **[Findings & Anti-Patterns](guides/findings-and-anti-patterns.md)** and our dated public audit log in **[CORRECTIONS.md](CORRECTIONS.md)**.

---

## Run the Benchmarks on Your Own Mac

```bash
git clone https://github.com/natefriedman/macos-local-llm-recipes.git
cd macos-local-llm-recipes
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[metal]"

# 0. Read-only check of any already-running server (Ollama / LM Studio / oMLX / llama.cpp)
macos-llm-bench check

# 1. Measure your Mac's real Metal memory bandwidth & FP16 compute
macos-llm-bench metal

# 2. Verify any running local OpenAI-compatible server (6-gate readiness check)
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 16384

# 3. Run our deterministic hard intelligence suites (macOS Seatbelt sandboxed)
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```

See [`benchmarks/README.md`](benchmarks/README.md) for soak, concurrency, prefix-cache, and Cortheon commands — and [`CONTRIBUTING.md`](CONTRIBUTING.md) if you own a **24 GB, 32 GB, 36 GB, 48 GB, 64 GB, 96 GB, or 256 GB Mac** and want to contribute verified numbers.

---

## Maintainer, Corrections & Advisory

Maintained by **Nate Friedman** ([@natefriedman](https://github.com/natefriedman)).

- **Spot an error or regression?** Open an [Issue](https://github.com/natefriedman/macos-local-llm-recipes/issues) with your `sw_vers`, engine SHA, and `macos-llm-bench` receipt. Confirmed corrections are logged with dates in **[CORRECTIONS.md](CORRECTIONS.md)**.
- **Team / fleet Apple Silicon local-LLM setup & audits:** Open a GitHub issue or reach out via [@natefriedman](https://github.com/natefriedman) for team workstation qualification, benchmark harness audits, or custom local inference tuning.

---

## Credits & Standalone Scope

This repository is an **independent, standalone collection** of our own macOS configurations, empirical measurements, tuning discoveries, and benchmark runners.

We gratefully credit **[Sybil Solutions](https://github.com/sybil-solutions/local-ai-registry)** (`local-ai-registry` and `inference-optimisation-skill`) for pioneering the 6-gate qualification rigor, pinned launch contract discipline, and interleaved hill-climb methodology that helped shape our testing process. Every 6-gate qualification result noted in this repo was verified using unmodified upstream qualification gates alongside our own independent Track B, soak, concurrency, and Cortheon evaluations.

We also stand on the shoulders of the open-source Apple Silicon inference ecosystem — especially `llama.cpp`, `oMLX`, `mlx-serve`, `TensorFold`, `Slotstream`, Apple `MLX`, `ds4`, `Cortheon`, and the open-weights model labs and quantizers. See **[CREDITS.md](CREDITS.md)** for full attribution and links.

---

## License

MIT License — see **[LICENSE](LICENSE)**. Downloaded model weights remain governed by their respective upstream model licenses.
