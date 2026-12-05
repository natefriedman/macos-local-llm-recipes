# Getting Started: Zero to Local AI in 5 Minutes

This guide gets a high-performance, 100% private AI model running on your Apple Silicon Mac in **five minutes** — with **no `sudo` commands**, no paid subscriptions, and no cloud accounts.

---

## Step 1: Check Your Mac's Memory & Chip (10 seconds)

Click the **Apple menu (``)** at the top-left of your screen → **About This Mac**. Note two lines:
- **Memory:** e.g., `16 GB`, `24 GB`, `32 GB`, `36 GB`, `48 GB`, `64 GB`, `128 GB`
- **Chip:** e.g., `Apple M1 Pro`, `Apple M3`, `Apple M4 Max`, `Apple M5 Max`

*(Need an Intel Mac? These recipes are tuned specifically for Apple Silicon M1–M5 Metal GPUs.)*

---

## Step 2: Create a Safe Local Models Folder (Skip iCloud Eviction!)

> **Important macOS tip:** Never store multi-gigabyte AI models inside `~/Documents` or `~/Desktop` if iCloud Drive is enabled — macOS will silently try to upload and evict them. Use `~/models` instead:

```bash
mkdir -p ~/models
```

---

## Step 3: Install Your First Engine (`llama.cpp` — Easiest Start)

For beginners (especially on **16 GB** and **24–64 GB** Macs), start with **`llama.cpp`** — it installs cleanly via Homebrew or a single tarball, works across every M1–M5 Mac, and includes a **built-in ChatGPT-style web interface** right in Safari or Chrome.

```bash
# Option A: Easiest (Homebrew)
brew install llama.cpp huggingface-cli

# Option B: Exact pinned binary from our benchmarks (b12843)
# See engines/llama-cpp.md for the one-line tarball command.
```

*(For flagship 128 GB models like `Qwen3.8-Flash-Next` or `HY-4.0-Flash`, install [`oMLX`](../engines/omlx.md) instead — takes ~2 minutes with `uv` and Python 3.13.)*

---

## Step 4: Clone This Repository & Run Your First Model

Clone the repository to access every tier's `launch.sh` scripts, or run the **#1 beginner daily driver for any 16 GB+ Mac** right now (`Groot-19B-A3B Q4_0` — scored **28/28** on our coding/math/tool benchmark and types faster than you can read):

```bash
# 0. Clone the recipe hub (optional if you prefer running llama-server directly below)
git clone https://github.com/natefriedman/macos-local-llm-recipes.git
cd macos-local-llm-recipes
```

```bash
# 1. Download the pinned model (~10.3 GB)
hf download bartowski/GrootTeam_Groot-19B-A3B-261023-GGUF \
  GrootTeam_Groot-19B-A3B-261023-Q4_0.gguf \
  --revision 0025df0d03fb385344394f4e5afd73ce47da0680 \
  --local-dir ~/models/groot-19b-q4_0

# 2. Start the local server (keeps macOS default GPU limits — zero sudo)
llama-server \
  -m ~/models/groot-19b-q4_0/GrootTeam_Groot-19B-A3B-261023-Q4_0.gguf \
  -c 131072 -np 1 -fit off -fa on -ctk q4_0 -ctv q4_0 \
  -ngl 999 -b 1024 -ub 256 --no-mmproj --cache-ram 0 --poll 0 --jinja \
  --alias Groot-19B-A3B --host 127.0.0.1 --port 8080
```

> **Note on `hf` vs `huggingface-cli`:** Newer Hugging Face CLI installs use `hf download ...`; older Homebrew installs use `huggingface-cli download ...`. Both accept the exact same flags.

---

## Step 5: Start Chatting Immediately!

1. **In your browser (zero extra apps):** Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari or Chrome. You immediately get a clean local chat UI with streaming answers and collapsible thinking blocks.
2. **Quick 30-second terminal smoke test:**
   ```bash
   curl -s http://127.0.0.1:8080/v1/chat/completions \
     -H "Content-Type: application/json" \
     -d '{
       "model": "Groot-19B-A3B",
       "messages": [{"role": "user", "content": "Write a 3-line Python function to check if a word is a palindrome."}],
       "max_tokens": 256
     }' | python3 -m json.tool
   ```
3. **Connect your coding editor or desktop UI:** See **[Connecting Apps](connecting-apps.md)** for copy-paste configs for Cursor, Claude Code, Cline, Continue, Aider, Open WebUI, and Python.

---

## Quick Troubleshooting

- **First run takes a while to start:** The download happens once; afterwards, loading a 10 GB model from a Mac SSD takes ~3–10 seconds.
- **Slower than expected on battery:** Plug into AC power. macOS Low Power Mode throttles GPU clocks significantly.
- **"Out of memory" / Metal OOM error on 16 GB:** Close memory-hungry browser tabs, Docker containers, or other local model servers (run one model at a time). All recipes in `recipes/16gb/` are budgeted strictly inside macOS's default ~10.67 GiB GPU cap.
- **Model thinks forever before answering:** Cap thinking tokens! Adding `--reasoning-budget 2048` (in `llama.cpp`) or `thinking_budget_tokens: 2048–3072` (in `oMLX`) makes reasoning models **both faster AND smarter**. See [Findings & Anti-Patterns](findings-and-anti-patterns.md).
