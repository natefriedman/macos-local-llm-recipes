# Engine Guide: `llama.cpp` (Metal)

**Difficulty:** 🟢 Easy (1–2 minutes) · **Built-in Web UI:** ✅ Yes (`http://127.0.0.1:8080`) · **Pinned Builds:** `b12843` (recommended, `+6.5%` MoE Metal speedup) & `b12600`

`llama.cpp` is the easiest, most dependable way to start running local GGUF models on any Apple Silicon Mac (M1 through M5).

---

## Option A: Easiest Install (Homebrew)

```bash
brew install llama.cpp huggingface-cli
llama-server --version
```

Homebrew tracks recent `llama.cpp` releases and automatically uses Apple Metal GPU acceleration on Apple Silicon.

---

## Option B: Exact Pinned Prebuilt Binary (Reproduce Our Exact Benchmarks)

### `b12843` (Recommended — +6.5% Metal MoE decode speedup over `b12600`)
```bash
mkdir -p ~/runtimes/llama-b12843
curl -fL "https://github.com/ggml-org/llama.cpp/releases/download/b12843/llama-b12843-bin-macos-arm64.tar.gz" \
  -o /tmp/llama-b12843.tar.gz
tar -xzf /tmp/llama-b12843.tar.gz -C ~/runtimes/llama-b12843 --strip-components=1
~/runtimes/llama-b12843/llama-server --version
```

### `b12600` (SHA-256 Verified Baseline Build)
```bash
mkdir -p ~/runtimes/llama-b12600
curl -fL "https://github.com/ggml-org/llama.cpp/releases/download/b12600/llama-b12600-bin-macos-arm64.tar.gz" \
  -o /tmp/llama-b12600.tar.gz
echo "9ced6f8cbce915968a865ded7718c2c4d14a69876bf9abf544533aec9b76e975  /tmp/llama-b12600.tar.gz" | shasum -a 256 -c -
tar -xzf /tmp/llama-b12600.tar.gz -C ~/runtimes/llama-b12600 --strip-components=1
```

*(Note: Some recipes' `launch.sh` scripts check `LLAMA_SERVER` env var and default to `llama-server` on your `PATH`. Point `LLAMA_SERVER=~/runtimes/llama-b12843/llama-server` to use the pinned binary.)*

---

## Key Flags Explained (Why Our Recipes Set Them)

| Flag | What It Does | Why It Matters on macOS |
| :--- | :--- | :--- |
| `-ngl 999` (or `99`) | Offloads all transformer layers onto the Metal GPU | Full GPU speed instead of slow CPU fallback |
| `-fa on` | Enables Flash Attention | Faster long-context prefill + dramatically lower KV cache RAM |
| `-ctk q4_0 -ctv q4_0` (or `q8_0` / `f16`) | Sets KV cache precision | Essential on 16 GB Macs to fit 128K context inside the `~10.67 GiB` default Metal cap; use `f16` on 32 GB+ where memory allows |
| `-fit off` | Disables auto-shrinking context/layers | Guarantees exact, predictable context length and GPU residency |
| `-b 1024 -ub 256` (or `-b 2048 -ub 2048`) | Logical batch / physical micro-batch size | On 16 GB Macs, small `-ub 128..256` keeps Metal scratch buffers under `10.67 GiB`. On 2-client servers (`Flint-40B`), `-ub 2048` cuts head-of-line wait `10.5×`! |
| `--poll 0` | Disables busy-spin polling | Saves idle CPU/heat and consistently improves Metal decode stability |
| `--jinja` | Uses model's built-in chat/tool template | Required for accurate OpenAI tool calling |
| `--reasoning-format deepseek` | Splits `<think>...</think>` into `reasoning_content` | Keeps final visible answers clean for IDEs and agents |
| `--reasoning-budget 2048` | Caps thinking tokens per turn | Eliminates truncation failures (`+3` to `+17 pts` intelligence & `30–50%` faster wall time!) |
| `--n-cpu-moe N` | Keeps `N` MoE expert layers on CPU | Allows larger models like `Gemma 4 26B IQ3_S` (`--n-cpu-moe 2`) to fit cleanly on 16 GB Macs |
| `--no-ui` | Disables the built-in browser Web UI | Our benchmark harness uses `--no-ui`, while our recipe `launch.sh` scripts **keep the Web UI ON** by default so you can chat at `http://127.0.0.1:8080`! |
