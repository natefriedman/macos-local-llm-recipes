# Ternary-Bonsai-2-9B (`Q2_0` · 256K)

> **📚 Ultra-Small 256K Long-Context Option**  
> **Minimum Mac Memory:** `16GB` · **Verification:** Physically measured on 16 GB M1 Pro · **Setup:** 🟢 Easy (4 min · Homebrew `llama.cpp`)

---

## Plain-English Summary

Need a **tiny `2.8 GiB` download** that still fits a massive **256K-token context (~600 book pages)** on a 16 GB Mac with `q8_0` KV precision? `Ternary-Bonsai-2-9B` passed all 6 qualification gates at `26.9 tok/s` (~20 words/sec).

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Comfortable reading pace (`26.9 tok/s`, ~20 words/sec on M1 Pro) |
| **Context Memory** | 256K (~600 pages!) |
| **Multitasking Headroom** | 🟡 Moderate headroom (`6.99 GiB` at full 256K context — Chrome & VS Code fit comfortably) |
| **Download Size** | `~2.8 GiB` *(keep ≥ 20 GiB extra SSD free)* |
| **Vision (Images)** | ❌ Text / Code / Tools only |
| **Chip Compatibility** | Runs on **M1–M5**. Note: we tested 27B Bonsai variants too, which scored poorly on coding (`1/5`), so stick to [`Groot-19B-A3B`](../groot-19b-a3b/README.md) if coding accuracy is your priority. |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`llama.cpp`)
Follow [`engines/llama-cpp.md`](../../../engines/llama-cpp.md) to install **`llama.cpp b12600+`** (takes ~2–5 minutes once).

### 2. Download the Exact Pinned Weights (to `~/models/` — outside iCloud Drive!)
```bash
mkdir -p ~/models
hf download prism-ml/Ternary-Bonsai-2-9B-gguf \
  Ternary-Bonsai-2-9B-Q2_0.gguf \
  --revision 5b2abb02362efbed46bbe204014b02837778b2c2 \
  --local-dir ~/models/bonsai-2-9b
```

### 3. Launch the Local Server
```bash
./launch.sh
```
*(Run `./launch.sh --print-command` to inspect the exact command, or `./launch.sh --check` to validate files before booting.)*

### 4. Start Chatting
Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari or Chrome to chat immediately — no extra apps needed! (Or connect Cursor / Claude Code / Open WebUI to `http://127.0.0.1:8080/v1`.)

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M1 Pro 16 GB (16-core GPU, 168.6 GB/s measured) (`iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| Metric | Measured Result |
| :--- | :--- |
| **6-Gate Qualification** | **`6/6`** (`load`, `chat`, `reasoning`, `tools`, `long-context recall`, `≥15 tok/s`) |
| **Decode Speed** | **`26.9 tok/s`** |
| **Prefill Speed** | **`60 tok/s`** |
| **Intelligence** | Passed all 6 qualification gates including 256K long-context recall. |
| **macOS Swap Growth** | **`0.0 MiB`** |

---

## Technical Details & Why These Settings Work

- `-c 262144 -ctk q8_0 -ctv q8_0`: tiny `2.8 GiB` ternary weights leave room for full 256K 8-bit KV inside 16 GB.
- `--presence-penalty 1.0 --repeat-last-n 64`: Prism ML's recommended anti-repetition sampling for Bonsai-2.

### Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `prism-ml/Ternary-Bonsai-2-9B-gguf` | `5b2abb02362efbed46bbe204014b02837778b2c2` | `Ternary-Bonsai-2-9B-Q2_0.gguf` |

### Verify on Your Own Mac
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 65536
macos-llm-bench track-b-16gb --base-url http://127.0.0.1:8080/v1
```
