# Engine Guide: `mlx-serve` (Native MLX & Embedded `ds4` Binary)

**Difficulty:** 🟡 Moderate (2 minutes, single binary download) · **Pinned Version:** `v26.11.4` · **Upstream:** [ddalcu/mlx-serve](https://github.com/ddalcu/mlx-serve)

`mlx-serve` is a fast, standalone Apple Silicon binary (no Python venv needed!) that powers:
- Resident 284B **`DeepSeek-V4-Flash 0731`** via its embedded `ds4` Metal engine (`43.1 tok/s`)
- **`LFM2.5-24B-A2B 6-bit`** (`161.1 tok/s` decode, `5,265 tok/s` true server prefill)
- **`Inkling-2-Mini 4-bit` + `DFlash2`** (`130.7 tok/s` single-stream chain / `116.8 tok/s` @ 64K)
- **`Gemma 4 26B QAT4` + Google assistant drafter** (`130.9 tok/s`, single-pass experimental note)

---

## Step-by-Step Pinned Install (`v26.11.4`, SHA-256 Verified)

```bash
mkdir -p ~/runtimes/mlx-serve-26.11.4
curl -fL "https://github.com/ddalcu/mlx-serve/releases/download/v26.11.4/mlx-serve-bin-macos-arm64.tar.gz" \
  -o /tmp/mlx-serve-26.11.4.tar.gz
echo "2079e8649b4a25aed267bf43117ef23b026c833453f0cdd0eff2d328aa1e0832  /tmp/mlx-serve-26.11.4.tar.gz" | shasum -a 256 -c -
tar -xzf /tmp/mlx-serve-26.11.4.tar.gz -C ~/runtimes/mlx-serve-26.11.4
~/runtimes/mlx-serve-26.11.4/mlx-serve-macos-arm64/mlx-serve --help | head -n 20
```

---

## Essential `mlx-serve` Tips & Gotchas Discovered in Testing

1. **Pack-local `drafter/` folder for `Inkling-2-Mini` DFlash2:**
   The `inkling2` plugin checks for a `drafter/` subdirectory *inside* the model directory rather than an external `--drafter` flag. Symlink `ln -sfn /path/to/Inkling-2-Mini-DFlash2 /path/to/Inkling-2-Mini-4bit/drafter` so DFlash2 activates!
2. **Disable tree verification (`MLX_SERVE_INKLING2_TREE=0`) for single-client greedy Inkling:**
   Switching from default tree verification to plain chain verification lifted `Inkling-2-Mini` 4-bit pooled decode **`+5.8%`** (`123.6 → 130.7 tok/s`, `+11.8%` on prose).
3. **Default thinking on `LFM2.5` & `DeepSeek-V4-Flash`:**
   For models where clients omit `chat_template_kwargs: {"enable_thinking": true}`, configure `$HOME/.mlx-serve/model-settings.json` keyed by both the model path and its `realpath` (our `launch.sh` scripts do this cleanly in an isolated `HOME` directory!). Note: on 16 GB `Qwen3.5-9B` / `Ornith-9B`, `mlx-serve 26.11.4` ignored `model-settings.json` for `--model` CLI launches — pass `"chat_template_kwargs": {"enable_thinking": true}` from your client when using those models.
4. **Embedded `ds4` Metal engine (`--engine ds4`):**
   For 284B `DeepSeek-V4-Flash 0731`, pass `--engine ds4 --no-ds4-mtp`. Disabling the MTP sidecar saves `3.6 GiB` of mmap, avoids shrinking prefill chunks (`8192 → 4096`), and runs **`+10.5%` faster** (`43.1` vs `38.7–39.4 tok/s`).
5. **Known `v26.11.4` caveat:** `--reasoning-budget 3072` did not cap Gemma 4 thinking tokens in our Track B v2 A/B. Use `oMLX 0.8.4` (`thinking_budget_tokens: 3072`) if you want reliable server-side thinking budgets on `Gemma 4 26B`.
