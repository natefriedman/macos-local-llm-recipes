# 10-User Clean-Install Performance Verification

This protocol verifies that a Mac owner can go from a fresh clone of [`macos-local-llm-recipes`](https://github.com/natefriedman/macos-local-llm-recipes) to a running local model and reproduce measured performance on their own hardware — **unaided, with zero `sudo` tweaks**.

It tests **setup reproducibility and runtime performance only** (visible answers, first-visible-token latency, tool calling, decode/prefill speed, and macOS `vm_stat` swap-out bytes) — not day-to-day usability or ongoing adoption.

---

## Verification Targets

1. **Unaided Clean Install & Check:** At least **`8 of 10`** participants go from a fresh clone to a running recipe and a completed `macos-llm-bench check` run unaided, with zero `sudo` tweaks.
2. **Independent Mac Performance Receipts:** At least **`3`** participants submit sanitized `macos-llm-bench check --out receipt.json` receipts from Macs outside the maintainer's lab (especially 16 GB, 24 GB, 32/36 GB, and 48/64 GB Macs) to verify decode/prefill speeds, visible answers, and `vm_stat` swap-out bytes on native hardware.

---

## Step-by-Step Verification Flow (~10–15 Minutes)

### Step 1: Pick Your Recipe from the Static Mac Lookup Page
Open the **[Static Mac Lookup Page](index.html)** (or `recipes/<your-ram>/README.md`) and pick one verified recipe matching your Mac's RAM tier:
- **8 GB Mac:** `recipes/8gb/lfm3-1.7b/` (`QAD-Q4_0`, `llama.cpp`)
- **16 GB Mac:** `recipes/16gb/groot-19b-a3b/` (`Q4_0`, `llama.cpp`) or `recipes/16gb/lfm2.5-24b-a2b/`
- **24 GB Mac:** `recipes/24gb/groot-19b-a3b-q4km/` (`Q4_K_M`, `llama.cpp`)
- **32–36 GB / 48–64 GB Mac:** Any recipe matching your RAM tier in `recipes/32gb-36gb/` or `recipes/48gb-64gb/` (especially helpful for verifying proxy tiers on native hardware)

### Step 2: Clean Install & Launch (Timed, Unaided)
Record start time, any errors or setup snags, and time to first local reply:
```bash
git clone https://github.com/natefriedman/macos-local-llm-recipes.git
cd macos-local-llm-recipes

# Follow the 3 commands in your chosen recipe README (install engine, hf download, ./launch.sh)
```

### Step 3: Run Read-Only `macos-llm-bench check`
With your local server running (either from `./launch.sh` OR an existing Ollama / LM Studio / `llama.app` / `oMLX` setup):
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
macos-llm-bench check --out my-mac-receipt.json
```
*(Read-only: never starts servers, never requires `sudo`, and never executes model-written code. Measures visible answers, first-visible-token latency, structured tool calling, same-pass decode/prefill speed, and macOS `vm_stat` swap-out bytes.)*

### Step 4 (Optional): Hardware Roofline or Full 6-Gate Readiness Check
If you want to include deeper performance numbers from your Mac:
```bash
# Measure your Mac's Metal memory bandwidth (requires pip install -e ".[metal]")
macos-llm-bench metal --out my-mac-metal.json

# Run the standalone 6-gate readiness check against your running server
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 16384 --out my-mac-readiness.json
```

### Step 5: Submit Your Sanitized Receipt
Open a GitHub Issue on [`natefriedman/macos-local-llm-recipes/issues`](https://github.com/natefriedman/macos-local-llm-recipes/issues) pasting:
- Your `my-mac-receipt.json` (contains only chip, RAM GB, macOS version, speeds, visible-answer/tool checks, and `vm_stat` swap-out bytes — zero hostnames or personal paths)
- Total install-to-first-reply minutes & the exact step where you hit any error (if any)
- Optional `my-mac-metal.json` or `my-mac-readiness.json` output if you ran Step 4
