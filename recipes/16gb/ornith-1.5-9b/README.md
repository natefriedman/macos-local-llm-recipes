# Ornith-1.5-9B (`oMLX 0.8.4` 4-bit + `TB=2048` · `2×64K`)

> **🪶 Compact 4.7 GiB Reasoning Model**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟡 Moderate (5 min · `oMLX 0.8.4` — or Easy `llama.cpp` option)

---

## Plain-English Summary

Tiny memory footprint (`4.69–5.40 GiB`), strong **`84.4` (`23/28`)** Track B accuracy with zero truncations when paired with a `2,048`-token thinking budget (`-45%` fewer tokens/task, `-28%` faster wall time), and `+24%` faster decode than `llama.cpp` (`31.3–33.9 tok/s` across 4 passes on `oMLX 0.8.4` vs `27.3 tok/s`).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Faster than reading (`31.3–33.9 tok/s`, peak `33.9 tok/s` / `136 tok/s` prefill on M1 Pro `oMLX 0.8.4`) |
| **Context Memory** | 2 × 64K (~150 pages × 2 slots) |
| **Multitasking Headroom** | 🟢 Plenty of room (`4.69 GiB` — leaves >11 GiB free for macOS and all desktop apps!) |
| **Download Size** | `~5.2 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5**. Note: when using `oMLX 0.8.4` with `2×64K`, always send an explicit `max_tokens` (e.g., `4096–8192`) from your client rather than leaving `max_tokens=65536`. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.4 (also verified on 0.8.0)`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download ornith-ai/Ornith-1.5-9B-MLX-4bit \
  --revision a48173b246ac705be75c05bedf1a0666db522d53 \
  --local-dir ~/models/Ornith-1.5-9B-MLX-4bit
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Ornith-1.5-9B-MLX-4bit`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, 168.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6 ×4`** (`31.3–33.9 tok/s` across 4 passes on `oMLX 0.8.4`, `0.0 MiB` swap-out) |
| **Decode Speed** | **`33.9 tok/s`** peak (`31.3–33.9` range across 4 passes) |
| **Prefill Speed** | **`136 tok/s`** (`oMLX 0.8.4`; earlier `0.8.0` run was `56 tok/s`) |
| **Intelligence (Track B (16 GB, 28 tasks))** | **`84.4`** (`23/28`) — TB=2048 eliminated 5/6 truncations -> 0/5, cut tok/task -45% (1662 -> 915) and wall time -28%. |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** (`0.0` across all logged passes) |

## Verified Variants

- **Faster-Prefill `llama.cpp` 128K Alternative (`141 tok/s` prefill!):** Download `bartowski/Ornith-1.5-9B-GGUF@1fc60d6805eaa18bbed4088391db9336eb9581c4` (`Ornith-1.5-9B-Q4_0.gguf`) and run with `-c 131072 -ctk q4_0 -ctv q4_0 -b 1024 -ub 512 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --reasoning-budget 2048` → `27.3 tok/s` dec / **`141 tok/s`** pref, `6.37 GiB` RSS (6/6 qualified).

---

## Technical Details & Why These Settings Work

- `thinking_budget_tokens: 2048` + `max_tokens: 8192`: prevents runaway thinking and avoids the `oMLX 0.8.4` 64K streaming hang.
- `model_type_override: "llm"`: keeps peak RSS down to `4.69 GiB`.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `ornith-ai/Ornith-1.5-9B-MLX-4bit` | `a48173b246ac705be75c05bedf1a0666db522d53` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
