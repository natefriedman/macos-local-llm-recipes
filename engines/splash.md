# Splash (`incoai/splash`) — Native Metal macOS Guide

**Splash** is a native Apple Silicon Metal inference server with built-in **DFlash2** speculative drafting, resident PLE (`--ple-memory off`), and 4-bit KV (`--kv-format nvfp4`) support — delivering our **fastest `Qwen4-35B-A3B` Track B decode on Apple Silicon (`317.7 tok/s` short / `308.8` LC on `v1.8.0` `int8`; `155.7–225.5 tok/s` at 256K `nvfp4`; `48/48` & `32/32` clean 15m soaks)**.

---

## Pinned Versions & Requirements

- **Current Recommended Release:** `v1.8.0` (`splash-1.8.0-arm64-macos26.tar.gz`)
  - **SHA-256:** `b7c16546f663a8ba40270951248db0ee7c72ec482f644fa574cac30e80a9255a`
- **Prior Verified Release (`#651`):** `v1.7.6` (`splash-1.7.6-arm64-macos26.tar.gz`)
  - **SHA-256:** `c46573ebf623a2a7e54c9a1a8b676783bdca6a9ff013a47cf26743f75ef93765`
- **Platform:** Apple Silicon Mac (M3+ / M5 NAX recommended; macOS 26.4+ bundle)

---

## Installation (`v1.8.0`)

```bash
mkdir -p ~/runtimes/splash-1.8.0
curl -fL \
  "https://github.com/incoai/splash/releases/download/1.8.0/splash-1.8.0-arm64-macos26.tar.gz" \
  -o /tmp/splash-1.8.0.tar.gz
echo "b7c16546f663a8ba40270951248db0ee7c72ec482f644fa574cac30e80a9255a  /tmp/splash-1.8.0.tar.gz" | shasum -a 256 -c -
tar -xzf /tmp/splash-1.8.0.tar.gz -C ~/runtimes/splash-1.8.0
```

---

## Key Flags Used in Our Verified Recipes

| Flag | Purpose |
| :--- | :--- |
| `--model-dir <first-shard.gguf>` | Path to the primary GGUF file (or shard `00001-of-00002.gguf`) |
| `--draft-model <dir>` | Path to the pinned `DFlash2` drafter directory (`incoai/Qwen4-35B-A3B-DFlash2` on `1.8.0`, `RadixArk/Qwen4-35B-A3B-Dflash2` on `1.7.6`/`1.7.8`) |
| `--max-context 128K` / `256K` | Context window (`128K` `int8` default passed `48/48` soak; `256K` `--kv-format nvfp4` passed `32/32` soak) |
| `--kv-format nvfp4` | 4-bit KV cache verified clean at `256K` (`155.7–225.5 tok/s`, `32/32` soak, `0.0 MiB` swap-out; note 128K `nvfp4` hit 1 reasoning-cap empty turn at `46/48`) |
| `--ple-memory off` | Keeps Per-Layer Embeddings (PLE) resident in GPU unified memory instead of paging from SSD |
| `--thinking-token-budget 3072` | Enforces thinking budget cleanly (verified fixed for Inkling-2-Mini in `v1.8.0` `#1091`) |
| `--offline --no-webui --max-cache-disk 0 --idle-release off` | Deterministic headless OpenAI-compatible serving |
