# Engine Guide: `oMLX` (Apple Silicon MLX Server)

**Difficulty:** 🟡 Moderate (3 minutes, Python 3.13 + `uv`) · **Pinned Versions:** `v0.8.0`, `v0.8.4`, `v0.8.5`, & `v0.8.6rc1` · **Upstream:** [jundot/omlx](https://github.com/jundot/omlx)

`oMLX` powers our #1 128 GB daily driver (`Qwen3.8-Flash-Next`), `Qwen4-35B-A3B` (`93.4` 3-seed Track B & `6,142 tok/s` 128K prefill + Vision), `HY-4.0-Flash 220B + 64B SSD Engram`, `GLM-5.3-Flash 320B`, `Swift-1.5-27B`, `Qwen3.8-27B`, `Gemma 4 26B`, and our 16 GB `Qwen3.5-9B` (+65% over `llama.cpp`) and `Ornith-1.5-9B` recipes.

---

## Pinned Versions Tested (`0.8.0`, `0.8.4`, `0.8.5`, & `0.8.6rc1`)

Our recipes pin each `oMLX` release in its own virtualenv so every launch matches the exact verified build:

| Version | Use For These Recipes | Verified Scope |
| :---: | :--- | :--- |
| **`oMLX 0.8.0`** | `Qwen3.8-Flash-Next` (`128K` / `256K` / persistent SSD cache), `GLM-5.3-Flash 320B`, `Qwen3.8-27B` | Verified `0`-swap compliance (`#568` & `#577` merged), `107.9 tok/s` peak on `Flash-Next`, and `31.7–37.9 tok/s` 128K lab decode on `GLM-5.3-Flash 320B`. |
| **`oMLX 0.8.4`** | `HY-4.0-Flash 220B`, `Swift-1.5-27B`, `Gemma 4 26B`, `Inkling-2-Mini oQ4e`, 16 GB `Qwen3.5-9B`, `Ornith-1.5-9B`, & `Bolt-E4B` (`16 GB` + `8 GB`) | Adds `HY-4.0` DFly2 + Engram SSD offload, `VLM MTP` for Gemma 4, DFlash drafters, TurboQuant 4-bit KV (`TQ4`), and full `1×128K` 16 GB serving. |
| **`oMLX 0.8.5`** | `Qwen4-35B-A3B oQ4e-mtp` (`1207` MTP & prior MTP) + `Cortheon v2.11.0+` (`28/30` AIME) | `152.0–186.4 / 5,593` (`n=2`), **`93.4` (`66/72`)** 3-seed Track B + Vision + `48/48` clean soak (`0.0 MiB` swap). Requires `xgrammar` in the venv. |
| **`oMLX 0.8.6rc1`** | `Qwen4-35B-A3B oQ4e` + `incoai` / `RadixArk` DFlash2 | Peak **`5,970–6,142 tok/s`** 128K prefill (`incoai` DF2) and **`56/56` (`100%`)** clean 15m soaks on both DFlash2 drafters (`0.0 MiB` swap). |

---

## Step-by-Step Isolated Install (macOS 15+, Apple Silicon)

Install `uv` and Python 3.13 if you don't have them:
```bash
brew install uv python@3.13
```

### Install `oMLX 0.8.0` (SHA-256 Verified)
```bash
mkdir -p ~/runtimes/omlx-0.8.0/downloads
curl -fL "https://github.com/jundot/omlx/releases/download/v0.8.0/omlx-0.8.0-cp313-cp313-macosx_15_0_universal2.whl" \
  -o ~/runtimes/omlx-0.8.0/downloads/omlx-0.8.0-cp313-cp313-macosx_15_0_universal2.whl
echo "b6f579145b5b982bd877f321b9718d74e9ce57264138346ca6850c4e75250c8c  $HOME/runtimes/omlx-0.8.0/downloads/omlx-0.8.0-cp313-cp313-macosx_15_0_universal2.whl" | shasum -a 256 -c -

uv venv --python python3.13 ~/runtimes/omlx-0.8.0/venv
uv pip install --python ~/runtimes/omlx-0.8.0/venv/bin/python \
  ~/runtimes/omlx-0.8.0/downloads/omlx-0.8.0-cp313-cp313-macosx_15_0_universal2.whl
~/runtimes/omlx-0.8.0/venv/bin/omlx serve --help | head -n 20
```

### Install `oMLX 0.8.4` (SHA-256 Verified)
```bash
mkdir -p ~/runtimes/omlx-0.8.4/downloads
curl -fL "https://github.com/jundot/omlx/releases/download/v0.8.4/omlx-0.8.4-cp313-cp313-macosx_15_0_universal2.whl" \
  -o ~/runtimes/omlx-0.8.4/downloads/omlx-0.8.4-cp313-cp313-macosx_15_0_universal2.whl
echo "42d5f45c21368d2d1edd5aa843407d545a4188f98dd601284dfe0edca768c230  $HOME/runtimes/omlx-0.8.4/downloads/omlx-0.8.4-cp313-cp313-macosx_15_0_universal2.whl" | shasum -a 256 -c -

uv venv --python python3.13 ~/runtimes/omlx-0.8.4/venv
uv pip install --python ~/runtimes/omlx-0.8.4/venv/bin/python \
  ~/runtimes/omlx-0.8.4/downloads/omlx-0.8.4-cp313-cp313-macosx_15_0_universal2.whl
```

### Install `oMLX 0.8.5` (SHA-256 Verified, for `Qwen4-35B-A3B`)
```bash
mkdir -p ~/runtimes/omlx-0.8.5/downloads
curl -fL "https://github.com/jundot/omlx/releases/download/v0.8.5/omlx-0.8.5-cp313-cp313-macosx_15_0_universal2.whl" \
  -o ~/runtimes/omlx-0.8.5/downloads/omlx-0.8.5-cp313-cp313-macosx_15_0_universal2.whl
echo "435da683ba7d7ddefff139042b8efa8a1595be99dd5788527833b7f2010c8859  $HOME/runtimes/omlx-0.8.5/downloads/omlx-0.8.5-cp313-cp313-macosx_15_0_universal2.whl" | shasum -a 256 -c -

uv venv --python python3.13 ~/runtimes/omlx-0.8.5/venv
uv pip install --python ~/runtimes/omlx-0.8.5/venv/bin/python \
  ~/runtimes/omlx-0.8.5/downloads/omlx-0.8.5-cp313-cp313-macosx_15_0_universal2.whl xgrammar
```

*(For optional `oMLX 0.8.6rc1` DFlash2 runs: wheel `omlx-0.8.6rc1-cp313-cp313-macosx_15_0_universal2.whl`, SHA-256 `1da6257cf12d5e3e9040ee554a50bbdba27b82ba16255a0aaaa2eefe0c3b67a8`.)*

---

## Key `oMLX` Settings & Proven Tips

1. **Always isolate `--base-path` per recipe:** `oMLX` reads `<base-path>/model_settings.json` (`"version": 2` on `0.8.0`, `"version": 3` on `0.8.4`). Giving each recipe its own state folder prevents settings collisions.
2. **Thinking budget (biggest quality + speed win):** Set in `model_settings.json`:
   ```json
   "enable_thinking": true,
   "thinking_budget_enabled": true,
   "thinking_budget_tokens": 3072
   ```
   *(Use `2048` on 16 GB 9B models like `Qwen3.5-9B` and `Ornith-1.5-9B`.)*
3. **M5 NAX `a8_prefill_enabled: true`:** Boosts prefill ~24–30% on **Apple M5** chips with zero measurable accuracy loss. On **M1–M4** Macs, leave `a8_prefill_enabled: false` (no NAX hardware benefit).
4. **Prefix caching sweet spots (tested on 116K–119K contexts):**
   - **Hot RAM cache (`8 GB` sweet spot):** `--hot-cache-max-size 8GB` with `OMLX_CACHE_ENABLED=1 OMLX_HOT_CACHE_ONLY=1 OMLX_GDN_SNAPSHOT_STORAGE=embedded` cuts 116K warm TTFT **14.2×** (`44.66 s → 3.15 s`).
   - **Persistent SSD restart cache:** `--hot-cache-max-size 4GB --paged-ssd-cache-dir <dir> --paged-ssd-cache-max-size 16GB --hot-cache-write-through` with `OMLX_CACHE_ENABLED=1 OMLX_HOT_CACHE_ONLY=0 OMLX_GDN_SNAPSHOT_STORAGE=embedded` recovers 119K tokens across a process restart **8.1×** faster (`45.48 s → 5.61 s`).
5. **Memory guard on 220B–320B SSD-offloaded models:** Pass `--memory-guard aggressive` on `GLM-5.3-Flash` and `HY-4.0-Flash` (eliminates throttling and boosts prefill up to `3.7×` with `0.0 MiB` swap).
6. **Preliminary `0.8.4` `chunked_prefill` note:** In a single-seed (`seed=941`) 2-client 56K preemption probe on `oMLX 0.8.4`, enabling `chunked_prefill: true` cut short-client TTFT (`18.80 s → 2.10 s`) while dropping 1 of 3 recall needles on the preempted 56K prompt across both `balanced` and `decode` priority arms (not yet re-tested on `0.8.5`; see [`recipes/experimental/README.md`](../recipes/experimental/README.md)).
