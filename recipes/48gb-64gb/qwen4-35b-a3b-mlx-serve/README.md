# Qwen4-35B-A3B (`mlx-serve 26.12.2` `oQ4e-mtp` + Vision · 256K)

> **🖼️ Fastest Mac 256K Prefill (`4,131 tok/s`) + Native Vision (`134.5 tok/s` · `0` Swapouts)**  
> **Minimum Mac Memory:** `48GB–64GB` (`46.97 GiB` wired at 256K) · **Verification:** Measured on 128 GB M5 Max (`local-ai-registry #651`) · **Setup:** 🟡 Moderate (2 min · `mlx-serve 26.12.2`)

---

## Plain-English Summary

Full **256K multimodal `Qwen4-35B-A3B`** with **native Vision**, built-in MTP speculative decoding (`--mtp`), and GPU-resident PLE (`--ple-gpu`) on **`mlx-serve 26.12.2`**! Hits **`134.5 tok/s` decode / `4,131 tok/s` prefill at 256K** (`222.9K` 80%-depth needle PASS in `55.4 s`, `0` swapouts) — beating `oMLX 0.8.5` (`126.9 / 3,639`) by **`+6.0%` decode and `+13.5%` prefill** on the exact same `oQ4e-mtp` weights!

*(Want peak text/coding decode speed at `213.9 tok/s` 128K / `316 tok/s` Track B? See [`recipes/48gb-64gb/qwen4-35b-a3b/`](../qwen4-35b-a3b/README.md) on Splash 1.7.6.)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`134.5 tok/s` at 256K / `155.2 tok/s` at 128K; **`4,131 tok/s`** cold 256K prefill!) |
| **Context Memory** | `256K` (~600 pages; set `CTX_SIZE=131072` for 128K) |
| **Multitasking Headroom** | 🟠 Tight on 64 GB at 256K (`46.97 GiB` wired); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~32.8 GiB` |
| **Vision (Images)** | ✅ Supported natively |
| **Chip Compatibility** | Runs across Apple Silicon Macs (`macOS 15+`); M5 NAX hits peak `4,131 tok/s` prefill. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`mlx-serve 26.12.2`)
Follow [`engines/mlx-serve.md`](../../../engines/mlx-serve.md) to install **`mlx-serve v26.12.2`** (takes ~2 minutes once).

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
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen4-35B-A3B-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (256K, `v26.12.2`)** | **`6/6`** (`134.5 / 4,131` · `222,906`-token 80%-depth `kit_needle` PASS in `55.4 s` · `local-ai-registry #651`) |
| **6-Gate Qualification (128K, `v26.12.1`)** | **`6/6 ×2`** (`155.2 / 2,944` pass 1 · `132.6 / 2,739` pass 2) |
| **Track B v2 (256K, `--reasoning-budget 3072`)** | **`90.6` (`21/24`, `0` trunc)** — Coding `5/8`, Math `6/6`, Tools `6/6`, LC `4/4` @ **`169.66`** short / **`141.43`** LC tok/s |
| **Peak Wired / RSS / Swap Growth** | **`46.97 GiB` wired** · `31.77 GiB` RSS · **`0.0 MiB` swap-outs** |

---

## Technical Details & Why These Settings Work

- `--mtp --ple-gpu`: keeps Per-Layer Embeddings resident on the Metal GPU while running Qwen4's native MTP speculative head — no separate external drafter needed.
- `v26.12.2` brings an `+10%` Qwen4 prefill jump and clean 256K handling (`8K` past-128K draft window) while preserving native multimodal Vision.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` | `1818a053e7a73515b84be7661dd628c4db7e375f` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
