# Qwen4-35B-A3B (`oMLX 0.8.5` / `0.8.6rc1` `oQ4e-mtp` + A8 Prefill + Vision · 128K)

> **⚡ Fastest Mac 128K Qwen4 Prefill (`5,593–6,142 tok/s`) + 3-Seed `93.4` Track B (`66/72`) + Clean Soaks (`48/48` & `56/56`)**  
> **Minimum Mac Memory:** `48GB–64GB` (`45.79 GiB` peak system wired, `22.12 GiB` process RSS at 128K) · **Verification:** Measured on 128 GB M5 Max (`2/2` `6/6`-gate qual + 72-task Track B v2 + 15m soaks) · **Setup:** 🟡 Moderate (2 min · `oMLX 0.8.5` + `xgrammar`)

---

## Plain-English Summary

Multimodal **128K `Qwen4-35B-A3B`** on **`oMLX 0.8.5`** with the **Dec 7 (`1207`) updated Lightning MTP weights**, **INT8 A8 prefill**, **resident PLE**, and an enforced **`3,072`-token thinking budget**.

- **`oMLX 0.8.5` + Dec 7 `1207` MTP (`@b2ba2a33`):** Qualified `6/6 ×2` at **`169.2 tok/s` median (`152.0–186.4`, `n=2`) decode / `5,593 tok/s` prefill** (`0.0 MiB` swap-out) and scored **`93.4` (`66/72`, `0` truncations)** on 3-seed Track B v2 at **`218.85` short / `159.68` LC tok/s** — our highest `oMLX` 3-seed AST score with native Vision! *(Prior `0.8.5` MTP `@1818a053` also passed a clean `48/48` `100%` 15-minute soak with `0.0 MiB` swap-out.)*
- **`oMLX 0.8.6rc1` + `DFlash2` variants:** Adding `incoai/Qwen4-35B-A3B-DFlash2` on `0.8.6rc1` hit **`6,056 tok/s` median (`5,970–6,142`, `n=2`) 128K prefill** (fastest M5 Max Qwen4 prefill observed!) with `147.8–154.8 tok/s` decode, **`56/56` (`100%`) clean 15m soak**, and `89.6` (`62/72`) Track B (`221.33 / 173.11 tok/s`), while `RadixArk` DFlash2 hit `124.3–136.7 / 5,535–5,744`, **`56/56` (`100%`) clean 15m soak**, and `92.7` (`65/72`).

*(Need 256K context with Vision? See [`qwen4-35b-a3b-mlx-serve`](../qwen4-35b-a3b-mlx-serve/README.md). Need maximum text-only decode speed at `>308 tok/s` Track B? See [`qwen4-35b-a3b`](../qwen4-35b-a3b/README.md) on Splash 1.8.0.)*

| At a Glance | Details |
| :--- | :--- |
| **What It Feels Like** | Instant long-context ingestion (`5,593–6,142 tok/s` prefill) and `152.0–186.4 tok/s` Lab decode (`218.85 tok/s` short Track B) |
| **Context Memory** | `128K` (~300 pages, uncompressed KV; set `TURBOQUANT_KV=1` for tighter memory) |
| **Multitasking Headroom** | 🟠 Tight on 64 GB (`45.79 GiB` peak system wired); 🟢 Effortless on 128 GB+ |
| **Download Size** | `~32.8 GiB` |
| **Vision (Images)** | ✅ Supported natively |
| **Thinking Budget** | Enforced `THINKING_BUDGET=3072` via `model_settings.json` (`0` truncations across 72 Track B tasks) |

---

## Step-by-Step Quick Start

### 1. Install the Engine (`oMLX 0.8.5` + `xgrammar`)
Follow [`engines/omlx.md`](../../../engines/omlx.md) to install **`oMLX 0.8.5`**, and ensure `xgrammar` is present inside the `oMLX 0.8.5` virtualenv (`pip install xgrammar`).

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
*(Run `./launch.sh --print-command` to inspect the command, or `./launch.sh --check` to validate files and `model_settings.json` before booting.)*

### 4. Start Chatting
Connect Open WebUI, Cursor, Claude Code, Cline, or Python to `http://127.0.0.1:8080/v1` (model ID: `Qwen4-35B-A3B-oQ4e-mtp`). See [Connecting Apps](../../../guides/connecting-apps.md).

---

## Verified Benchmark Metrics

- **Measured Hardware:** Apple M5 Max 128 GB (40-core GPU, `524.6 GB/s` measured, macOS `27.2.1`, `iogpu.wired_limit_mb=0`, AC power, zero `sudo` tweaks)

| `oMLX` Build & Variant (128K, `vision: true`) | 6-Gate Lab (`dec / pref`, `n=2`) | 15-Min Soak (Valid Visible) | 3-Seed Track B v2 (`72` tasks, `TB=3072`) | Swap-Out |
| :--- | :---: | :---: | :---: | :---: |
| **`oMLX 0.8.5` + Dec 7 `1207` MTP** *(default)* | **`169.2` med (`152.0–186.4`) / `5,593`** | *(48/48 passed on `0.8.5` prior MTP)* | **`93.4` (`66/72`, `0` trunc)** @ `218.85 / 159.68` | **`0.0 MiB`** |
| **`oMLX 0.8.6rc1` + `incoai` DFlash2** | `151.3` med (`147.8–154.8`) / **`6,056` (`5,970–6,142`)** | **PASS (`56/56` = `100%`)** | `89.6` (`62/72`, `0` trunc) @ `221.33 / 173.11` | **`0.0 MiB`** |
| **`oMLX 0.8.6rc1` + `RadixArk` DFlash2** | `130.5` med (`124.3–136.7`) / `5,640` (`5,535–5,744`) | **PASS (`56/56` = `100%`)** | `92.7` (`65/72`, `0` trunc) @ `209.34 / 163.27` | **`0.0 MiB`** |
| **`oMLX 0.8.5` prior MTP (`@1818a053`)** | `141.9` med (`135.7–148.1`) / `5,035` (`4,702–5,367`) | **PASS (`48/48` = `100%`)** | `92.7` (`65/72`, `0` trunc) @ `189.16 / 136.30` | **`0.0 MiB`** |

---

## Technical Details & Exact Pinned Checkpoints

| Hugging Face Repo | Exact Commit SHA | Files |
| :--- | :--- | :--- |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` *(Dec 7 `1207` MTP)* | `b2ba2a33a33b9885ec2795ad418bcf54735499d1` | Full repo directory |
| `mlx-community/Qwen4-35B-A3B-oQ4e-mtp` *(prior MTP)* | `1818a053e7a73515b84be7661dd628c4db7e375f` | Full repo directory |
| `incoai/Qwen4-35B-A3B-DFlash2` *(for `0.8.6rc1`)* | `c5a9152602aa9af9165e518f1df3aa09688217fe` | Full repo directory |

### Verify on Your Own Mac
```bash
macos-llm-bench check --base-url http://127.0.0.1:8080/v1
```
