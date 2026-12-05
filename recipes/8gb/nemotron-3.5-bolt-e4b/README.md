# Nemotron-3.5-Bolt-E4B (`oMLX 0.8.4` 4-bit · `32K + TQ4` KV for 8 GB Macs)

> **🎯 Strong 8 GB MLX Agent (`71.9` Track B · `100%` Tools & Math)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air (`local-ai-registry #637`) · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4`)

---

## Plain-English Summary

Our **first MLX / `oMLX` recipe verified `6/6 ×2` + 15-minute soaked on an 8 GB fanless MacBook Air**! Combining 4-bit MLX weights (`4.23 GB`) with **`32K` + 4-bit `TurboQuant` KV** (`+0.36 GB` KV) eliminates the `64K f16` OOM and delivers **`28.6 tok/s`** decode (`21.3 tok/s` sustained fanless soak, `25` turns, `0` errors), **`319 tok/s`** prefill, and **`71.9` (`21/28`, `100%` Tools, `100%` Math, `0` truncations)** on Track B.

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Comfortable reading pace (`28.6 tok/s` cold / `21.3 tok/s` sustained fanless on M2 Air 8 GB) |
| **Context Memory** | 32K (~75 pages) |
| **Multitasking Headroom** | 🟠 Tight on 8 GB (`~4.59 GB` weights + KV — close heavy browser tabs while running) |
| **Download Size** | `~4.11 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only (`model_type_override: "llm"`) |
| **Chip Compatibility** | Runs on **every 8 GB+ M1–M5 Mac**. On 16 GB+ Macs, see [`recipes/16gb/nemotron-3.5-bolt-e4b/`](../../16gb/nemotron-3.5-bolt-e4b/README.md) for `128K` / `2×64K` (`44.4–46.7 tok/s`). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4`** (takes ~3 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download lmstudio-community/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit \
  --revision 4274caa99dbacb12cbbca9bd9595a5063a33880f \
  --local-dir ~/models/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M2 MacBook Air 8 GB (fanless, 10-core GPU, `91.0 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×2`** (`28.6 / 319` pass 1 · `24.0 / 253` pass 2 · merged in `local-ai-registry #637`) |
| **15-Min Endurance Soak** | **PASS** — `21.3 tok/s` sustained, `25` turns, `0` errors |
| **Intelligence (Track B, 28 tasks, `RB=2048`)** | **`71.9`** (`21/28`) — `37.5%` Coding, `100%` Tools, `100%` Math, `50%` LC, `0` truncations |
| **Footprint / Thermal Note** | `4.23 GB` weights + `0.36 GB` 25K KV (`-16%` pass-2 fanless thermal drift; `THINKING_BUDGET=0` disables thinking cap if desired) |

---

## Technical Details & Why These Settings Work

- `turboquant_kv_enabled: true` (`4`-bit `TQ4` KV) + `max_context_window: 32768`: at `64K` `f16` KV, this same model hit `[METAL] Insufficient Memory (kIOGPUCommandBufferCallbackErrorOutOfMemory)` during prefill on 8 GB. Switching to `32K + TQ4` kept total GPU allocation cleanly under `~5.33 GiB`.
- `model_type_override: "llm"` and `qwen35_ane_prefill_enabled: false`: prevents extra vision/ANE buffer allocations on 8 GB Macs.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `lmstudio-community/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit` | `4274caa99dbacb12cbbca9bd9595a5063a33880f` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 16384
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
