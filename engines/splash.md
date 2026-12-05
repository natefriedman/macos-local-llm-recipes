# Splash (`incoai/splash`) — Native Metal macOS Guide

**Splash** is a native Apple Silicon Metal inference server with built-in **DFlash2** speculative drafting and resident PLE (`--ple-memory off`) support — delivering our **fastest `Qwen4-35B-A3B` decode on Apple Silicon (`213.9 tok/s` at 128K / `147.5 tok/s` at 256K; `316 tok/s` on Track B v2)**.

---

## Pinned Version & Requirements

- **Pinned Release:** `v1.7.6` (`splash-1.7.6-arm64-macos26.tar.gz`)
- **Platform:** Apple Silicon Mac (M3+ / M5 NAX recommended; macOS 26.4+ bundle)
- **SHA-256:** `c46573ebf623a2a7e54c9a1a8b676783bdca6a9ff013a47cf26743f75ef93765`

---

## Installation

```bash
mkdir -p ~/runtimes/splash-1.7.6
curl -L \
  "https://github.com/incoai/splash/releases/download/1.7.6/splash-1.7.6-arm64-macos26.tar.gz" \
  -o /tmp/splash-1.7.6.tar.gz
shasum -a 256 /tmp/splash-1.7.6.tar.gz
# Verify: c46573ebf623a2a7e54c9a1a8b676783bdca6a9ff013a47cf26743f75ef93765
tar -xzf /tmp/splash-1.7.6.tar.gz -C ~/runtimes/splash-1.7.6
```

---

## Key Flags Used in Our Verified Recipes

| Flag | Purpose |
| :--- | :--- |
| `--model-dir <first-shard.gguf>` | Path to the primary GGUF file (or shard `00001-of-00002.gguf`) |
| `--draft-model <dir>` | Path to the pinned `DFlash2` drafter directory (`RadixArk/Qwen4-35B-A3B-Dflash2`) |
| `--max-context 128K` / `256K` | Context window (`128K` for maximum `213.9 tok/s` decode; `256K` uses `44.42 GiB` wired on M5 Max) |
| `--ple-memory off` | Keeps Per-Layer Embeddings (PLE) resident in GPU unified memory instead of paging from SSD |
| `--offline --no-webui --max-cache-disk 0 --idle-release off` | Deterministic headless OpenAI-compatible serving |
