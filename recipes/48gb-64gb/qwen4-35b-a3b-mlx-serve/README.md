# Qwen4-35B-A3B (`mlx-serve 26.12.2` `oQ4e-mtp` + Vision · 256K)

> **🖼️ Fastest Mac 256K Prefill (`4,644 tok/s` med) + Native Vision (`168.3 tok/s` med · `33/33` Clean Soak · `0.0 MiB` Swap-Out)**  
> **Minimum Mac Memory:** `48GB–64GB` (`46.97 GiB` wired at 256K) · **Verification:** Measured on 128 GB M5 Max (`2/2` `6/6` at 256K · `local-ai-registry #651`) · **Setup:** 🟡 Moderate (2 min · `mlx-serve 26.12.2`)

---

## Plain-English Summary

Full **256K multimodal `Qwen4-35B-A3B`** with **native Vision**, built-in **Dec 7 (`1207`) MTP speculative decoding** (`--mtp`), and GPU-resident PLE (`--ple-gpu`) on **`mlx-serve 26.12.2`**.

- **256K (`v26.12.2` + Dec 7 `1207` MTP `@b2ba2a33`):** Qualified `6/6 ×2` at **`168.3 tok/s` median (`150.5–186.0`, `n=2`) decode / `4,644 tok/s` median (`4,593–4,694`, `n=2`) prefill** with **`0.0 MiB` swap-out** — jumping sharply from `134.5 / 4,131` on the earlier MTP revision.
- **Prior MTP compliance & endurance (`@1818a053`, [`#651`](https://github.com/sybil-solutions/local-ai-registry/pull/651)):** Passed 256K `222.9K` 80%-depth `kit_needle` in `55.4 s` (`134.5 / 4,131`, beating `oMLX 0.8.5` `#634`'s `126.9 / 3,639` on identical weights), scored **`90.6` (`21/24`, `0` truncations)** on Track B v2 (`--reasoning-budget 3072`), and passed a **15-minute soak cleanly (`33/33` valid visible turns = `100%`, `0.0 MiB` swap-out)** on `v26.12.1`.

*(Want peak text/coding decode speed at `>308 tok/s` Track B? See [`recipes/48gb-64gb/qwen4-35b-a3b/`](../qwen4-35b-a3b/README.md) on Splash 1.8.0. Want peak 128K prefill + `93.4` 3-seed Track B with Vision? See [`qwen4-35b-a3b-omlx`](../qwen4-35b-a3b-omlx/README.md).)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Blink-and-it's-done (`150.5–186.0 tok/s` at 256K; **`4,593–4,694 tok/s`** cold 256K prefill!) |
| **Context Memory** | `256K` (~600 pages; set `CTX_SIZE=131072` for 128K) |
| **Multitasking Headroom** | 🟠 Tight on 64 GB at 256K (`46.97 GiB` wired); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~32.8 GiB` |
| **Vision (Images)** | ✅ Supported natively |
| **Chip Compatibility** | Runs across Apple Silicon Macs (`macOS 15+`); M5 NAX hits peak `4,694 tok/s` prefill. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`mlx-serve 26.12.2`)
Follow [`engines/mlx-serve.md`](../../../engines/mlx-serve.md) to install **`mlx-serve v26.12.2`** (takes ~2 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download mlx-community/Qwen4-35B-A3B-oQ4e-mtp \
  --revision b2ba2a33a33b9885ec2795ad418bcf54735499d1 \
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

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification (256K, `v26.12.2` + `1207` MTP, `n=2`)** | **`6/6 ×2`** — Pass 1: **`186.0 / 4,593`** · Pass 2: **`150.5 / 4,694`** · median **`168.3 / 4,644`** · **`0.0 MiB` swap-out** |
| **6-Gate Qualification (256K, `v26.12.2` prior MTP, `#651`)** | **`6/6`** (`134.5 / 4,131` · `222,906`-token 80%-depth `kit_needle` PASS in `55.4 s` · `46.97 GiB` wired) |
| **15-Min Endurance Soak (`v26.12.1` prior MTP)** | **PASSED (`33/33` valid visible turns = `100%`)** · `32` pairs · `0` request errors · `0` empty · **`0.0 MiB` swap-out** |
| **Track B v2 (256K, `--reasoning-budget 3072`, prior MTP)** | **`90.6` (`21/24`, `0` trunc)** — Coding `5/8`, Math `6/6`, Tools `6/6`, LC `4/4` @ **`169.66`** short / **`141.43`** LC tok/s |
| **Peak Wired / RSS / Swap-Out** | **`46.97 GiB` wired** · `31.77 GiB` RSS · **`0.0 MiB` swap-outs** |

---

## Technical Details & Why These Settings Work

- `--mtp --ple-gpu`: keeps Per-Layer Embeddings resident on the Metal GPU while running Qwen4's native MTP speculative head — no separate external drafter needed.
- `v26.12.2` + Dec 7 `1207` MTP weights lift 256K decode to `150.5–186.0 tok/s` and prefill to `4,593–4,694 tok/s` while preserving native multimodal Vision.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` *(Dec 7 `1207` MTP)* | `b2ba2a33a33b9885ec2795ad418bcf54735499d1` | Full repo directory |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` *(prior MTP `#651`)* | `1818a053e7a73515b84be7661dd628c4db7e375f` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
macos-llm-bench track-b-frontier --base-url http://127.0.0.1:8080/v1
```
