# Contributing Verified macOS Recipes & Hardware Measurements

Our initial verified baselines were physically measured on **8 GB Apple M2 MacBook Air**, **16 GB Apple M1 Pro**, and **128 GB Apple M5 Max**. If you own a **16 GB (M1–M5 Air/Pro/Max), 24 GB, 32 GB, 36 GB, 48 GB, 64 GB, 96 GB, 192 GB, or 256 GB Mac** (or another 8 GB Mac), your real-world measurements make this repository dramatically more useful for everyone!

---

## Ground Rules for Verified Submissions

To keep every recommended recipe trustworthy for everyday Mac users:

1. **Out-of-the-box macOS defaults:** Run on AC power with macOS's default GPU wired limit (`sysctl iogpu.wired_limit_mb` = `0`, zero `sudo` tweaks). If a recipe requires raising the wired limit or a patched runtime, submit it under `recipes/experimental/`.
2. **Exact pins:** Include exact engine version (e.g., `llama.cpp b12843`, `oMLX 0.8.0`), exact Hugging Face repo, full 40-character commit SHA, and exact GGUF/pack filename(s).
3. **One server at a time & clean thermals:** Close heavy GPU workloads while measuring; record your Mac's Metal roofline using `macos-llm-bench metal`.
4. **Honest provenance:** Never extrapolate numbers across different chips or memory tiers — tag every measurement with the exact chip, GPU core count, RAM size, and macOS version.
5. **No personal data:** Strip personal hostnames, `/Users/<name>/...` paths, and API tokens from submitted JSON/Markdown files.

---

## Step-by-Step: How to Verify and Submit a Recipe

### 1. Set up the standalone benchmark CLI

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[metal]"
```

### 2. Record your Mac's hardware roofline

```bash
macos-llm-bench metal --out results/my-mac-metal.json
```

### 3. Start your local server and run verification

For any **recommended** recipe:
- Run the **6-gate readiness check** (at the recipe's full target context, e.g., `65536` or `131072` — or at least `16384` for quick sanity checks):
  ```bash
  macos-llm-bench readiness \
    --base-url http://127.0.0.1:8080/v1 \
    --context-tokens 131072 \
    --out results/readiness.json
  ```
- Run **Track B** (16 GB / compact models) or **Track B v2 Frontier** (24 GB+ / frontier models):
  ```bash
  # For 16 GB tier models:
  macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1 --out results/track-b.json

  # For 24 GB–128 GB+ frontier models:
  macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1 --out results/track-b-v2.json
  ```
- *(Recommended for flagship recipes)* Run a **10–15 minute soak** checking for `0.0 MiB` macOS swap growth:
  ```bash
  macos-llm-bench soak --base-url http://127.0.0.1:8080/v1 --minutes 10 --out results/soak.json
  ```

### 4. Add or update the recipe folder

Place your recipe inside the lowest unified memory folder where it runs cleanly inside macOS's default GPU wired cap (`recipes/<tier>/<model-slug>/`):
- `README.md` — Layperson Quick Start on top, technical details & metrics on bottom (follow any existing recipe as a template).
- `recipe.json` — Structured pins, hardware requirements, and metrics (validate with `pytest benchmarks/tests/`).
- `launch.sh` — Clean, path-independent launcher script using `$MODEL_DIR` / `$PORT` environment overrides.

### 5. Run repo checks before opening a PR

```bash
pytest benchmarks/tests/
```

---

## Most Wanted Hardware Measurements

We especially welcome verified runs on:
- **16 GB MacBook Air (M1 / M2 / M3 / M4 / M5)** — measuring real-world Air speeds on `Groot-19B-A3B Q4_0` and `LFM2.5-24B-A2B`.
- **24 GB Macs (M2 / M3 / M4 / M5)** — confirming real-world headroom on `Inkling-2-Mini EXL3` and `Groot-19B Q4_K_M`.
- **32 GB / 36 GB / 48 GB / 64 GB Macs (M1–M5 Pro & Max)** — direct physical verification of recipes currently labeled *"Measured on M5 Max 128 GB · Fits 32 GB+"*.
- **192 GB / 256 GB+ Mac Studio (M2/M3/M5 Ultra)** — full-residency `GLM-5.3-Flash`, `HY-4.0-Flash`, and `DeepSeek-V4-Flash`.
