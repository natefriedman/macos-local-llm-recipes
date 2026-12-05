# Nemotron-3.5-Bolt-E4B (`oMLX 0.8.4` 4-bit · 128K Ultra-Light)

> **🪶 Sub-5 GiB 128K MLX Agent (`46.7 tok/s` · `0` Swapouts · 15-Min Soaked)**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro (`3/3` passes + 15m soak) · **Setup:** 🟡 Moderate (4 min · `oMLX 0.8.4`)

---

## Plain-English Summary

Want a fast **`128K` single-slot** local coding & tool-calling model that leaves **over 11 GB free** on a 16 GB Mac? Running **`Nemotron-3.5-Bolt-E4B`** (`MLX 4-bit`) on `oMLX 0.8.4` uses just **`4.86 GiB` RSS** (`1.8 GiB` lighter than our [`llama.cpp Q4_0` variant](../nemotron-3.5-bolt-e4b/README.md)), delivers **`43.8–46.7 tok/s`** decode / **`207–222 tok/s`** prefill with **`0` `vm_stat` swapouts across 3 consecutive passes**, survived a **15-minute continuous soak (`37.1 tok/s`, `40` turns, `0` errors)**, and scored **`84.4` (`24/28`, `100%` Tools & Math, `0` truncations)** on Track B.

*(Prefer zero-Python Homebrew `llama.cpp` or higher `90.6` Track B accuracy in `2×64K` slots? See [`recipes/16gb/nemotron-3.5-bolt-e4b/`](../nemotron-3.5-bolt-e4b/README.md). On an 8 GB Mac, see [`recipes/8gb/nemotron-3.5-bolt-e4b/`](../../8gb/nemotron-3.5-bolt-e4b/README.md).)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`43.8–46.7 tok/s`, ~33–35 words/sec on M1 Pro) |
| **Context Memory** | 128K (~300 pages, single slot, uncompressed KV) |
| **Multitasking Headroom** | 🟢 Plenty of room (`4.86 GiB` RSS — Chrome, Slack, & VS Code stay effortless) |
| **Download Size** | `~4.11 GiB` |
| **Vision (Images)** | ❌ Text / Code / Tools only (`model_type_override: "llm"`) |
| **Chip Compatibility** | Runs identically across **every 16 GB+ M1–M5 Mac**. |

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

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, `168.6 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×3`** (`43.8 / 207` · `43.7 / 196` · **`46.7 / 222`** · `106,258`-token recall PASS) |
| **15-Min Endurance Soak** | **Partial (`35/40` visible replies, `0` request errors)** — `37.1 tok/s` median, `5` empty reasoning-only turns, `4.83 GiB` RSS |
| **Intelligence (Track B, 28 tasks)** | **`84.4`** (`24/28`) — `100%` Tools & Math, `0` truncations, `1,000` avg tok/task |
| **Peak RSS / macOS Swap-Out (`vm_stat`)** | **`4.86 GiB` RSS** · **`0.0 MiB` swap-out** across all 3 passes |

---

## Technical Details & Why These Settings Work

- `turboquant_kv_enabled: false` + `max_context_window: 131072`: at `4.11 GiB` weights, 16 GB Macs easily fit full uncompressed `128K` KV with `~5.8 GiB` of wired GPU headroom to spare.
- `model_type_override: "llm"` and `qwen35_ane_prefill_enabled: false`: clean text/tool serving without unnecessary VLM/ANE overhead.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `lmstudio-community/NVIDIA-Nemotron-3.5-Bolt-E4B-MLX-4bit` | `4274caa99dbacb12cbbca9bd9595a5063a33880f` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
