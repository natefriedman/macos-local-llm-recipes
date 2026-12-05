# Nemotron-3.5-Bolt-E4B (`oMLX 0.8.4` 4-bit · `32K + TQ4` KV for 8 GB Macs)

> **🎯 Strong 8 GB MLX Agent (`71.9` Track B · `100%` Tools & Math)**  
> **Minimum Mac Memory:** `8GB` · **Verification:** Physically measured on fanless 8 GB M2 MacBook Air (`local-ai-registry #637`) · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4`)

---

## Plain-English Summary

Our **first MLX / `oMLX` recipe verified `6/6 ×2` on an 8 GB fanless MacBook Air**! Combining 4-bit MLX weights (`4.23 GB`) with **`32K` + 4-bit `TurboQuant` KV** (`+0.36 GB` KV) eliminates the `64K f16` OOM and delivers **`28.6 tok/s`** decode (`21.3 tok/s` in a 15-minute fanless soak: `21/25` valid visible replies, `4` empty reasoning-only turns, `0` HTTP errors), **`319 tok/s`** prefill, and **`71.9` (`21/28`, `100%` Tools, `100%` Math, `0` truncations)** on Track B. **Memory caveat (`2026-12-05`):** although net swap-file growth appeared smaller, raw `vm_stat` logs recorded **`2,105.9 MiB` (`2.06 GiB`)** and **`3,187.0 MiB` (`3.11 GiB`)** of cumulative OS swap-outs across the two 8 GB qualification passes — close other apps before running.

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
| **6-Gate Qualification** | **`6/6 ×2`** (`28.6 / 319` pass 1 · `24.0 / 253` pass 2 · merged in [`local-ai-registry #637`](https://github.com/sybil-solutions/local-ai-registry/pull/637)) |
| **15-Min Fanless Soak** | **Partial (`21/25` visible replies, `0` request errors)** — `21.3 tok/s` sustained, `4` empty reasoning-only turns |
| **Intelligence (Track B, 28 tasks, `TB=2048`)** | **`71.9`** (`21/28`) — `37.5%` Coding, `100%` Tools, `100%` Math, `50%` LC, `0` truncations |
| **macOS Swap-Out (`vm_stat`)** | **`2,105.9–3,187.0 MiB` (`2.06–3.11 GiB`)** across the 2 qual passes (`4.23 GB` weights + `0.36 GB` 25K KV; `-16%` pass-2 thermal drift) |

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
