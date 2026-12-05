# Engine Guide: `mlx-serve` (Native MLX & Embedded `ds4` Binary)

**Difficulty:** 🟡 Moderate (2 minutes, single binary download) · **Pinned Versions:** `v26.12.2`, `v26.12.1`, & `v26.11.4` · **Upstream:** [ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve)

`mlx-serve` is a fast, standalone Apple Silicon binary (no Python venv needed!) that powers:
- **`Qwen4-35B-A3B` (`oQ4e-mtp` + Vision, 256K)** on `v26.12.2` (`134.5 tok/s` decode, **`4,131 tok/s` prefill** — fastest Mac 256K prefill!)
- **`Gemma 4 26B QAT4` + Google assistant drafter** on `v26.12.1+` (`130.9 tok/s` Lab, **`84.4`** Track B v2 with fixed `--reasoning-budget 3072`!)
- **`LFM2.5-24B-A2B 6-bit`** on `v26.12.1` (`164.3 tok/s` decode, `5,265 tok/s` true server prefill)
- Resident 284B **`DeepSeek-V4-Flash 0731`** via its embedded `ds4` Metal engine (`43.1 tok/s`)
- **`Inkling-2-Mini 4-bit` + `DFlash2`** (`130.7 tok/s` single-stream chain / `116.8 tok/s` @ 64K)

---

## Step-by-Step Pinned Install (`v26.12.2`, SHA-256 Verified)

```bash
mkdir -p ~/runtimes/mlx-serve-26.12.2
curl -fL "https://github.com/ddalcu/mlx-serve/releases/download/v26.12.2/mlx-serve-bin-macos-arm64.tar.gz" \
  -o /tmp/mlx-serve-26.12.2.tar.gz
echo "1a51266901f533323d1167437d9bbc1c26b1b83beb55b8c3347eee6b11c01689  /tmp/mlx-serve-26.12.2.tar.gz" | shasum -a 256 -c -
tar -xzf /tmp/mlx-serve-26.12.2.tar.gz -C ~/runtimes/mlx-serve-26.12.2
~/runtimes/mlx-serve-26.12.2/mlx-serve-macos-arm64/mlx-serve --help | head -n 20
```

*(Need legacy `v26.11.4` for `ds4` / `Inkling-2-Mini` recipes? Release SHA-256: `2079e8649b4a25aed267bf43117ef23b026c833453f0cdd0eff2d328aa1e0832`.)*

---

## Essential `mlx-serve` Tips & Gotchas Discovered in Testing

1. **Gemma 4 `--reasoning-budget 3072` fixed in `v26.12.1+` (`#1445`):**
   Earlier `v26.11.4` only matched `<think>` tags rather than Gemma 4's `<|channel>thought` delimiters. Upgrading to **`v26.12.1+`** lifted `Gemma 4 26B` Track B v2 from `60.4 → 84.4` (`20/24`, `trunc=1`, beating `oMLX 0.8.4` `80.2`).
2. **GPU-resident PLE on `Qwen4-35B-A3B` (`--mtp --ple-gpu`):**
   On `v26.12.2`, `--mtp --ple-gpu` keeps Qwen4's Per-Layer Embeddings resident on Metal and beats `oMLX 0.8.5` on the exact same `oQ4e-mtp` weights at 256K (`134.5 / 4,131` vs `126.9 / 3,639`) with Vision intact.
3. **Pack-local `drafter/` folder for `Inkling-2-Mini` DFlash2:**
   The `inkling2` plugin checks for a `drafter/` subdirectory *inside* the model directory rather than an external `--drafter` flag. Symlink `ln -sfn /path/to/Inkling-2-Mini-DFlash2 /path/to/Inkling-2-Mini-4bit/drafter` so DFlash2 activates!
4. **Disable tree verification (`MLX_SERVE_INKLING2_TREE=0`) for single-client greedy Inkling:**
   Switching from default tree verification to plain chain verification lifted `Inkling-2-Mini` 4-bit pooled decode **`+5.8%`** (`123.6 → 130.7 tok/s`, `+11.8%` on prose).
5. **Default thinking on `LFM2.5` & `DeepSeek-V4-Flash`:**
   For models where clients omit `chat_template_kwargs: {"enable_thinking": true}`, configure `$HOME/.mlx-serve/model-settings.json` keyed by both the model path and its `realpath` (our `launch.sh` scripts do this cleanly in an isolated `HOME` directory!).
6. **Embedded `ds4` Metal engine (`--engine ds4`):**
   For 284B `DeepSeek-V4-Flash 0731`, pass `--engine ds4 --no-ds4-mtp`. Disabling the MTP sidecar saves `3.6 GiB` of mmap, avoids shrinking prefill chunks (`8192 → 4096`), and runs **`+10.5%` faster** (`43.1` vs `38.7–39.4 tok/s`).
