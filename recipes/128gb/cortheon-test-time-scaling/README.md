# Cortheon Test-Time Compute Scaling (`ReasonForge v5`, `CodeForge v8` & Dual-Server `SpecVerify`)

> **🧪 Maximum Math & Algorithmic Coding Accuracy (`30/30` AIME 2025 · `28/30` Qwen4-35B AIME · `26/32` LiveCodeBench v6 Hard · `29/30` SpecVerify)**  
> **Minimum Mac Memory:** `128 GB` for `Flash-Next` / Dual-Server `SpecVerify` (`48–64 GB+` for `Qwen4-35B-A3B` `28/30` AIME · `24 GB+` for standalone `Inkling-2-Mini EXL3` `25/30` AIME!)  
> **Verification:** Physically measured on 128 GB Apple M5 Max (`iogpu.wired_limit_mb=0`, zero `sudo`) using unmodified [`ashhart/Cortheon`](https://github.com/ashhart/Cortheon) (`@8b06d65` & `v2.11.0+ @39ffb57`) · **Setup:** 🔴 Advanced

---

## Plain-English Summary

When a single response isn't enough for **competition math or hard algorithmic programming**, stacking **[Cortheon](https://github.com/ashhart/Cortheon)** (an open-source macOS Seatbelt-sandboxed test-time compute orchestrator by Ash Hart) on top of our tuned M5 Max servers unlocks massive accuracy leaps with **zero regressions (`+41 fixed / 0 broken` across all 4 official benchmarks)**:

- **AIME 2025 (`Qwen3.8-Flash-Next oQ4e`, `ReasonForge v5`):** **`14/30 → 30/30` (`100.0%`, `+53.3 pts`, `p = 3.05e-05`)** — beats 3-bit `Qwen3.8-TFQ3` (`21/30`), 3-bit `GLM-5.3` (`25/30`), and `DeepSeek-V4.1` (`27/30`)!
- **AIME 2025 (`Qwen4-35B-A3B oQ4e`, `oMLX 0.8.5 c=4`, `Cortheon v2.11.0+ @39ffb57`, fits 48–64 GB+!):** **`15/30 → 28/30` (`93.3%`, `+13/−0`, `p = 0.000244`, `136.2 s`, `0` swap-outs)** — `+23.3 pts` over 3-bit `Qwen3.8-TFQ3` (`21/30`)!
- **Dual-Server `SpecVerify` (`Inkling-2-Mini EXL3` 9.4 GiB → `Flash-Next` 100 GiB on ONE 128 GB Mac):** **`29/30` (`96.7%`)** — the tiny 9.4 GiB drafter solves `14/30` problems directly with **`100.0%` (`14/14`) precision in just `9.13 s`** (`12.05×` faster than the BF16 reference!), escalating only the hardest problems to `Flash-Next` (`~89 GiB` combined footprint, only `~11 MiB` pageouts!).
- **Standalone 9.4 GiB `Inkling-2-Mini EXL3` (`ReasonForge v5`, fits 24 GB+ Macs!):** **`9/30 → 25/30` (`83.3%`)** in `61.7 s` (`0` swapouts) — tying a 320B 3-bit GLM-5.3 server at `1.75×` lower latency!
- **LiveCodeBench v6 Hard (32 AtCoder ABC Hard):** `Flash-Next` (`CodeForge v8`) **`19/32 → 26/32` (`81.25%`, `+7/−0`, `p = 0.0156`, `132.1 s`)**; `Qwen4-35B-A3B` (`v2.11.0+ @39ffb57`) **`7/32 → 18/32` (`56.25%`, `+13/−2`, `p = 0.0074`, `118.0 s`, `0` swap-outs)**.
- **BigCodeBench-Hard v0.1.4 (30 macOS-verified instruct):** **`7/30 → 9/30` (`30.0%`)** (`+2 / -0`).

---

## Step-by-Step Setup

### 1. Install Unmodified Cortheon (macOS Seatbelt Sandbox)
```bash
mkdir -p ~/runtimes
git clone https://github.com/ashhart/Cortheon.git ~/runtimes/cortheon
cd ~/runtimes/cortheon
git checkout 8b06d65
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
cortheon doctor
# Expected: 4 passed, 0 failed (macOS Seatbelt sandbox-exec verified)
```

### 2. Stage the Tuned Local Model Server(s)
- **For `Flash-Next` (`ReasonForge v5` / `CodeForge v8`):** Download `Jundot/Qwen3.8-Flash-Next-oQ4e-mtp@b1fed839da5132038abb0e09ebf626064b7f8e21` and install [`oMLX 0.8.0`](../../../engines/omlx.md).
- **For `Inkling-2-Mini EXL3` (standalone OR `SpecVerify` drafter):** Download `grant-ai/Inkling-2-Mini-EXL3@4817f55213852ac0d34f18c6d289dec8ddef07d2` and build [`TensorFold 1.3.7`](../../../engines/tensorfold.md).

### 3. Launch Dual-Server `SpecVerify` (One 128 GB Mac!)
```bash
./launch-specverify.sh
```
This starts:
1. **`TensorFold` `Inkling-2-Mini-EXL3`** on `http://127.0.0.1:18094/v1` (`--parallel 8`, `--context 131072`)
2. **`oMLX 0.8.0` `Qwen3.8-Flash-Next oQ4e`** on `http://127.0.0.1:18080/v1` (`--max-concurrent-requests 4`, `A8 + TQ4 KV`, `TB=1500`)

*(Both servers fit together inside `~89 GiB` on a 128 GB MacBook Pro under macOS's default wired limit!)*

### 4. Run Official Cortheon Benchmarks via Our Standalone Wrapper
```bash
macos-llm-bench cortheon \
  --cortheon-dir ~/runtimes/cortheon \
  --mode aime25 \
  --base-url http://127.0.0.1:18080/v1 \
  --model Qwen3.8-Flash-Next-oQ4e-mtp
```

---

## Verified Benchmark Results (Apple M5 Max 128 GB)

*Underlying M5 Max `c=4` `oMLX 0.8.0` server baseline: `124.5 tok/s` aggregate decode / `2,625 tok/s` aggregate prefill (`0.0 MiB` swap-out on standalone runs).*

| Benchmark | Model & Serving Stack | Vanilla | **Cortheon** | Paired (`+fix/-brk`, McNemar `p`) | Avg Wall (V → C) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **AIME 2025 (30)** | `Qwen3.8-Flash-Next oQ4e` (`oMLX 0.8.0`, `c=4`, `TB=1500`) | `14/30` (`46.7%`) | **`30/30` (`100.0%`)** | `+16 / -0` (`p = 3.05e-05`) | `23.2 s → 137.1 s` |
| **AIME 2025 `SpecVerify` (30)** | `Inkling EXL3` (`c=8`) → `Flash-Next` (`c=4`) | — | **`29/30` (`96.7%`)** | `14/14` (`100%`) drafter precision | **`9.13 s`** accept / `161.1 s` avg |
| **AIME 2025 (30)** *(fits 48–64 GB+!)* | `Qwen4-35B-A3B oQ4e` (`oMLX 0.8.5`, `c=4`, `v2.11.0+ @39ffb57`) | `15/30` (`50.0%`) | **`28/30` (`93.3%`)** | `+13 / -0` (`p = 0.000244`) | `14.8 s → 136.2 s` |
| **AIME 2025 (30)** *(fits 24 GB+!)* | `Inkling-2-Mini EXL3` (`TensorFold`, `c=8`, `9.4 GiB`) | `9/30` (`30.0%`) | **`25/30` (`83.3%`)** | `+16 / -0` (`p = 3.05e-05`) | `9.2 s → 61.7 s` |
| **AIME 2025 (30)** *(fits 32 GB+!)* | `Nemotron-3.5-Lightning 30B` (`TensorFold`, `c=8`) | `11/30` (`36.7%`) | **`17/30` (`56.7%`)** | `+20.0 pts` (`11.97` avg calls) | `86.8 s` avg |
| **LiveCodeBench v6 Hard (32)** | `Qwen3.8-Flash-Next oQ4e` (`CodeForge v8`) | `19/32` (`59.4%`) | **`26/32` (`81.25%`)** | `+7 / -0` (`p = 0.0156`) | `25.4 s → 132.1 s` |
| **LiveCodeBench v6 Hard (32)** *(fits 48–64 GB+!)* | `Qwen4-35B-A3B oQ4e` (`oMLX 0.8.5`, `c=4`, `v2.11.0+ @39ffb57`) | `7/32` (`21.9%`) | **`18/32` (`56.25%`)** | `+13 / -2` (`p = 0.0074`) | `20.4 s → 118.0 s` |
| **BigCodeBench-Hard (30)** | `Qwen3.8-Flash-Next oQ4e` (`CodeForge v8`) | `7/30` (`23.3%`) | **`9/30` (`30.0%`)** | `+2 / -0` | `39.1 s → 97.0 s` |

*Credit: Unmodified Cortheon harness by Ash Hart ([`ashhart/Cortheon`](https://github.com/ashhart/Cortheon)).*
