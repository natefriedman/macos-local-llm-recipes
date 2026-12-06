# Qwen4-35B-A3B (`oMLX 0.8.5` `oQ4e-mtp` + A8 Prefill + Vision · 128K)

> **⚡ Fastest Mac 128K Qwen4 Prefill (`4,702–5,367 tok/s`) + 3-Seed `92.7` Track B (`65/72` · `0.0 MiB` Swap-Out)**  
> **Minimum Mac Memory:** `48GB–64GB` (`45.79 GiB` peak system wired, `22.12 GiB` process RSS at 128K) · **Verification:** Measured on 128 GB M5 Max (`2/2` `6/6`-gate qual + 72-task Track B v2) · **Setup:** 🟡 Moderate (2 min · `oMLX 0.8.5` + `xgrammar`)

---

## Plain-English Summary

Multimodal **128K `Qwen4-35B-A3B`** on **`oMLX 0.8.5`** with **INT8 A8 prefill**, **Lightning MTP** (depth 6), **resident PLE**, and an enforced **`3,072`-token thinking budget**. Across two independent 128K qualification passes on Apple M5 Max 128 GB, it hit **`135.7–148.1 tok/s` decode** and **`4,702–5,367 tok/s` prefill** with **`0.0 MiB` `vm_stat` swap-outs**, then scored **`92.7` (`65/72`, `0` truncations)** on 3-seed Track B v2 (`100%` Math, `100%` Tools, `100%` Long Context @ `189.16` short / `136.30` LC tok/s).

*(Need 256K context with Vision? See [`qwen4-35b-a3b-mlx-serve`](../qwen4-35b-a3b-mlx-serve/README.md). Need maximum text-only decode speed at `162.1–213.9 tok/s`? See [`qwen4-35b-a3b`](../qwen4-35b-a3b/README.md) on Splash 1.7.6.)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant long-context ingestion (`4,702–5,367 tok/s` prefill) and `135.7–148.1 tok/s` decode (`189.16 tok/s` short Track B) |
| **Context Memory** | `128K` (~300 pages, uncompressed KV; set `TURBOQUANT_KV=1` for tighter memory) |
| **Multitasking Headroom** | 🟠 Tight on 64 GB (`45.79 GiB` peak system wired); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~32.8 GiB` |
| **Vision (Images)** | ✅ Supported natively |
| **Thinking Budget** | Enforced `THINKING_BUDGET=3072` via `model_settings.json` (`0` truncations across 72 Track B tasks) |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX 0.8.5` + `xgrammar`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.5`**, and ensure `xgrammar` is present inside the `oMLX 0.8.5` virtualenv (`pip install xgrammar`).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download mlx-community/Qwen4-35B-A3B-oQ4e-mtp \
  --revision 1818a053e7a73515b84be7661dd628c4db7e375f \
  --local-dir ~/models/Qwen4-35B-A3B-oQ4e-mtp
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the command, or `./launch.sh --check` to validate files and `model_settings.json` before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen4-35B-A3B-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, macOS `27.2.1`, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (128K, `n=2`)** | **`6/6 ×2`** — Pass 1: `135.7` dec / `4,702` pref · Pass 2: `148.1` dec / `5,367` pref (`median 141.9 / 5,035`) |
| **3-Seed Track B v2 (`72` tasks, `TB=3072`)** | **`92.7` (`65/72`, `0` trunc)** — Coding `17/24`, Math `18/18`, Tools `18/18`, LC `12/12` @ **`189.16`** short / **`136.30`** LC tok/s |
| **Peak Wired / Process RSS / Swap-Out** | **`45.79 GiB` system wired** · `22.12 GiB` RSS · **`0.0 MiB` `vm_stat` swap-out** |

---

## Technical Details & Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` | `1818a053e7a73515b84be7661dd628c4db7e375f` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
```
