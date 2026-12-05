# Qwen4-35B-A3B (`Splash 1.7.6` `UD-Q4_K_M` + `DFlash2` · 128K / 256K)

> **🚀 #1 M5 Max `Qwen4-35B-A3B` Decode (`213.9 tok/s` 128K · `147.5 tok/s` 256K · `93.8` Track B v2 @ `316 tok/s`!)**  
> **Minimum Mac Memory:** `48GB–64GB` (`44.42 GiB` wired at 256K) · **Verification:** Measured on 128 GB M5 Max (`local-ai-registry #651`) · **Setup:** 🟡 Moderate (3 min · `Splash 1.7.6`)

---

## Plain-English Summary

Our **fastest high-intelligence model under 64 GB** — combining Unsloth's `UD-Q4_K_M` `Qwen4-35B-A3B` with RadixArk's `DFlash2` drafter and resident PLE (`--ple-memory off`) on `Splash 1.7.6`. Delivers **`162.1–213.9 tok/s` decode / `4,200–4,251 tok/s` prefill at 128K** (2 passes), **`147.5 / 3,695` at 256K** (matched 256K vs `oMLX 0.8.5` `#634`'s `126.9`: `+16.2%`, 1 run; `222.9K` needle PASS and `0.0 MiB` swap-out), and a **`93.8` (`22/24`, `0` truncations, `100%` Math/Tools/LC)** Track B v2 score at **`316.17 tok/s` short / `306.39 tok/s` long-context** (`TB=3072`). *(Note: the 15-minute 128K soak had `0` HTTP/stream errors across `48` requests — `36/36` recall turns passed, while `0/11` long-form turns produced valid visible answers because the soak harness capped output at `1,536` tokens before reasoning completed; `launch.sh` defaults `--thinking-token-budget 3072`.)*

*(Need native **Vision** on `Qwen4-35B-A3B` at `256K` with `4,131 tok/s` prefill? See [`recipes/48gb-64gb/qwen4-35b-a3b-mlx-serve/`](../qwen4-35b-a3b-mlx-serve/README.md).)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`213.9 tok/s` 128K / `147.5 tok/s` 256K Lab; **`316 tok/s`** real-world Track B v2 on M5 Max!) |
| **Context Memory** | `128K` default (~300 pages) or `MAX_CONTEXT=256K` (~600 pages) |
| **Multitasking Headroom** | 🟡 Comfortable on 64 GB (`44.42 GiB` peak wired at 256K); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~33.5 GiB` (`32.76 GiB` model + `0.74 GiB` DFlash2 drafter) |
| **Vision (Images)** | ❌ Text / Code / Tools only (for Vision, use [`qwen4-35b-a3b-mlx-serve`](../qwen4-35b-a3b-mlx-serve/README.md)) |
| **Chip Compatibility** | Built for Apple Silicon **M3+ / M5 (NAX)** (`macOS 26.4+` Splash bundle). |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`Splash 1.7.6`)
Follow [`engines/splash.md`](../../../engines/splash.md) to install **`Splash 1.7.6`** (takes ~2 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download unsloth/Qwen4-35B-A3B-GGUF \
  UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf \
  UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00002-of-00002.gguf \
  --revision 85a51187d937d87d799be9a10fa30732ee31432c \
  --local-dir ~/models/qwen4-35b-a3b-ud-q4km

hf download RadixArk/Qwen4-35B-A3B-Dflash2 \
  --revision cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7 \
  --local-dir ~/models/Qwen4-35B-A3B-Dflash2
```

### 3. Launch the Local Server
```bash
# Default 128K (peak 213.9 tok/s Lab / 316 tok/s Track B):
./launch.sh

# Or full 256K context (147.5 tok/s dec / 3,695 pref, 44.42 GiB wired):
MAX_CONTEXT=256K ./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `local/qwen4-35b-a3b`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (128K)** | **`6/6 ×2`** (`162.1 / 4,251` pass 1 · `213.9 / 4,200` pass 2 · `0.0 MiB` swap-out · [`local-ai-registry #651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)) |
| **6-Gate Qualification (256K)** | **`6/6`** (`147.5 / 3,695` · `222,906`-token 80%-depth `kit_needle` PASS in `60.2 s` · `44.42 GiB` wired · `0` swapouts) |
| **15-Min Endurance Soak (128K)** | **Partial (`36/48` passed, `0` request errors)** — `36/36` recall turns passed, `0/11` long turns visible (truncated by 1,536-token soak harness cap), `0.0 MiB` swap-out |
| **Intelligence (Track B v2, 24 tasks, `TB=3072`)** | **`93.8`** (`22/24`, `0` truncations) — `100%` Math, `100%` Tools, `100%` 64K–110K LC, `75%` Coding @ **`316.17` short / `306.39` LC tok/s** |
| **macOS Swap-Out (`vm_stat`)** | **`0.0 MiB`** (`0` swapouts across 128K & 256K runs) |

---

## Technical Details & Why These Settings Work

- `--draft-model` (`RadixArk/Qwen4-35B-A3B-Dflash2`): speculative DFlash2 drafting drives decode past `210 tok/s` on Sybil Lab and past `310 tok/s` on realistic coding/math workloads.
- `--ple-memory off`: keeps Qwen4's Per-Layer Embeddings resident in unified memory instead of paging from disk, preventing decode stalls.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `unsloth/Qwen4-35B-A3B-GGUF` | `85a51187d937d87d799be9a10fa30732ee31432c` | `UD-Q4_K_M/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf`, `00002-of-00002.gguf` |
| `RadixArk/Qwen4-35B-A3B-Dflash2` | `cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
