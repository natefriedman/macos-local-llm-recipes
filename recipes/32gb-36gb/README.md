# 32 GB – 36 GB Mac Recipes (Apple Silicon M1–M5)

**Default macOS Metal GPU Budget:** `~21.3–24 GiB` (32 GB Mac) · `~27 GiB` (36 GB Mac) (`iogpu.wired_limit_mb=0`, **zero `sudo` tweaks**)  
**Provenance Note:** Recipes in this folder were **physically measured on a 128 GB Apple M5 Max** (`524.6 GB/s` bandwidth) and sized (`15–20 GiB` weights) to fit 32–36 GB Macs. **You can also run every recipe in [`16gb/`](../16gb/README.md) and [`24gb/`](../24gb/README.md) with massive headroom!**

> **32 GB vs. 36 GB tip:** On a **32 GB** Mac running 18–20 GiB models (`Ornith-35B`, `LFM2.5 6-bit`), use `128K` context or `q8_0` / 4-bit `TurboQuant` KV if you multitask heavily. On a **36 GB** Mac, full `256K` uncompressed `f16` KV fits easily.

---

## Pick Your 32–36 GB Model in 30 Seconds

| If You Want... | Pick This Recipe | Setup | M5 Max Measured Speed | Frontier Intelligence (Track B v2) | Chip Note |
| :--- | :--- | :---: | :--- | :---: | :--- |
| 🏆 **Highest Intelligence in 32 GB (4-bit + Vision)** | **[Inkling-2-Mini 4-bit (`oMLX` / `Splash 1.8.0` / `mlx-serve`)](inkling-2-mini-4bit/README.md)** | 🟡 Moderate | `103–106` (`oMLX`) · `176.3` (`Splash 1.8.0` Track B) | **`92.7`** (`22/24`, `oMLX`) · `88.9` (`62/72`, `Splash 1.8.0`) | Set `a8_prefill_enabled: false` on M1–M4 |
| 🚀 **All-Time Fastest Lab Peak (`307.1 tok/s`!)** | **[Nemotron-3.5-Lightning-30B (`TensorFold 1.4.2`)](nemotron-3.5-lightning-30b/README.md)** | 🟡 Moderate (`TensorFold 1.4.2`) | **`266.2` med (`225.2–307.1`)** Lab · `281.0` Track B | `75.0` (3-seed `53/72`, `TB=4096`) | Prebuilt `1.4.2` binary; `#638` merged |
| 🥇 **Fastest Easy-Setup 35B MoE (`#1 Global`)** | **[Ornith-1.5-35B-A3B (`Q4_K_M + MTP`)](ornith-1.5-35b-a3b-q4km/README.md)** | 🟢 Easy (`llama.cpp`) | **`145.9 tok/s`** Lab (`b12843`) · `161.4` short | **`86.5`** (`20/24`, `RB=3072`) | Works on **M1–M5**; merged in `#638` |
| 🧠 **Deep Math/Logic 27B (`100%` Math/Tools/LC)** | **[Qwen3.8-27B-Pi (`Q4_K_M`)](qwen3.8-27b-pi/README.md)** | 🟢 Easy (`llama.cpp`) | `28.2 tok/s` dec / `265` pref | **`90.6`** (`21/24`, `RB=2048`) | Works on **M1–M5** |
| ✨ **Fastest Dense 27B (`#1 Global`)** | **[Swift-1.5-Qwen3.8-27B (`oQ4e + MTP`)](swift-1.5-qwen3.8-27b/README.md)** | 🟡 Moderate (`oMLX 0.8.4`) | **`64.4 tok/s`** Lab / `758` pref | **`86.5`** (`20/24`, `TB=3072`) | Strictly beats base `Qwen3.8-27B`; merged in `#638` |
| 🖼️ **Best 4-Bit Multimodal Gemma (`mlx-serve` & `oMLX`)** | **[Gemma 4 26B (`mlx-serve 26.12.1+`)](gemma-4-26b-a4b-mlx-serve/README.md)** · **[`oMLX 0.8.4`](gemma-4-26b-a4b-qat4/README.md)** | 🟡 Moderate | **`130.9 tok/s`** (`mlx-serve`) · `83.2` (`oMLX`) | **`84.4`** (`mlx-serve`) · `80.2` (`oMLX`) | Vision + working thinking budgets; both merged in `#638` |
| ⚡ **Fastest Cold Prefill (`5,265 tok/s`!)** | **[LFM2.5-24B-A2B (`MLX 6-bit`)](lfm2.5-24b-a2b-6bit/README.md)** | 🟡 Moderate (`mlx-serve`) | **`164.3 tok/s`** (`v26.12.1`) / **`5,265`** true pref | `68.8` (`17/24`) | Great for huge-document ingestion (`#654`) |

---

## Complete 32–36 GB Roster (All 9 Passed 6/6 Qualification on M5 Max)

| Recipe | Engine | Quant | Context | Download Size | Lab Decode / Prefill | Track B v2 (24 tasks) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **[nemotron-3.5-lightning-30b](nemotron-3.5-lightning-30b/README.md)** ★ | `TensorFold 1.4.2` | `MLX 4-bit + MTP` | `256K` | `17.0 GiB` | **`266.2`** (`225.2–307.1`) / `2,198` | `75.0` (3-seed `53/72`, `TB=4096`) |
| **[inkling-2-mini-4bit](inkling-2-mini-4bit/README.md)** ★ | `oMLX 0.8.4` / `mlx-serve` | `oQ4e MTP` / `4-bit + DFlash2` | `256K` | `16.0 GiB` | `103.2` / `111.8` (`TREE=0`, `157.3` short) | **`92.7`** (`22/24`, `oMLX TB=3072`) |
| **[ornith-1.5-35b-a3b-q4km](ornith-1.5-35b-a3b-q4km/README.md)** ★ | `llama.cpp b12843` | `Q4_K_M` + `draft-mtp` | `256K` | `20.0 GiB` | **`145.9`** / `763` (`98.9 @64K`) | **`86.5`** (`20/24`, `RB=3072`) |
| **[swift-1.5-qwen3.8-27b](swift-1.5-qwen3.8-27b/README.md)** ★ | `oMLX 0.8.4` | `oQ4e-mtp` (`A8` / `A16`) | `128K` | `16.0 GiB` | **`64.4`** / `758` (`61.5` A16) | **`86.5`** (`20/24`, `TB=3072`) |
| **[qwen3.8-27b-pi](qwen3.8-27b-pi/README.md)** ★ | `llama.cpp b12600` | `Q4_K_M` (`f16` KV) | `256K` | `15.4 GiB` | `28.2` / `265` | **`90.6`** (`21/24`, `RB=2048`) |
| **[gemma-4-26b-a4b-mlx-serve](gemma-4-26b-a4b-mlx-serve/README.md)** ★ | `mlx-serve 26.12.1+` | `QAT-MLX-4bit` + Drafter | `256K` | `15.8 GiB` | **`130.9`** / `1,071` (`126.3 / 982` comp) | **`84.4`** (`20/24`, `RB=3072`) |
| **[gemma-4-26b-a4b-qat4](gemma-4-26b-a4b-qat4/README.md)** | `oMLX 0.8.4` | `QAT-MLX-4bit` + `VLM MTP` | `256K` | `15.8 GiB` | `83.2` / `1,446` | `80.2` (`19/24`, `TB=3072`) |
| **[qwen3.8-27b](qwen3.8-27b/README.md)** | `oMLX 0.8.0` | `oQ4e-mtp` (`A8` / `A16`) | `256K` | `16.0 GiB` | `72.9` (`54.2` A16) / `486` | `83.3` (`19/24`, `TB=3072`) |
| **[lfm2.5-24b-a2b-6bit](lfm2.5-24b-a2b-6bit/README.md)** | `mlx-serve 26.12.1` | `MLX 6-bit` | `128K` | `18.0 GiB` | **`164.3`** / `3,910` (`5,265` true) | `68.8` (`17/24`) |
