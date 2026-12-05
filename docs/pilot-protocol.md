# 10-User Clean-Install & Completed-Work Pilot Protocol

This protocol tests whether a Mac owner can go from a fresh clone of [`macos-local-llm-recipes`](https://github.com/natefriedman/macos-local-llm-recipes) to a working local model completing a real bounded engineering task — **unaided, with zero `sudo` tweaks** — and whether installation or launching is the real bottleneck.

---

## Success Criteria (Pilot Exit Gate)

1. **Unaided Completion:** At least **`8 of 10`** participants complete the clean-install setup and finish the bounded maintenance task unaided.
2. **Outside Mac Receipts:** At least **`3`** participants submit sanitized `macos-llm-bench check --out receipt.json` receipts from Macs outside the maintainer's lab (especially 16 GB, 24 GB, 32/36 GB, and 48/64 GB Macs).
3. **7-Day Repeat Check:** Follow-up 7 days later logging whether the participant still used their local setup during the week (and if not, why).

---

## Step-by-Step Participant Flow (~15–20 Minutes)

### Step 1: Pick Your Recipe from the Static Mac Lookup Page
Open the **[Static Mac Lookup Page](index.html)** (or `recipes/<your-ram>/README.md`) and pick one verified recipe matching your Mac's RAM tier:
- **8 GB Mac:** `recipes/8gb/lfm3-1.7b/` (`QAD-Q4_0`, `llama.cpp`)
- **16 GB Mac (primary pilot tier):** `recipes/16gb/groot-19b-a3b/` (`Q4_0`, `llama.cpp`) or `recipes/16gb/lfm2.5-24b-a2b/`
- **24 GB+ Mac:** `recipes/24gb/groot-19b-a3b-q4km/` (`Q4_K_M`, `llama.cpp`)

### Step 2: Clean Install & Launch (Timed, Unaided)
Record start time, any friction/errors hit, and time to first local reply:
```bash
git clone https://github.com/natefriedman/macos-local-llm-recipes.git
cd macos-local-llm-recipes

# Follow the 3 commands in your chosen recipe README (install engine, hf download, ./launch.sh)
```

### Step 3: Run Read-Only `macos-llm-bench check`
With your local server running (either from `./launch.sh` OR your existing Ollama / LM Studio / `llama.app` setup):
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
macos-llm-bench check --out my-mac-receipt.json
```
*(Read-only: never starts servers, never requires `sudo`, and never executes model-written code.)*

### Step 4: Bounded Completed-Work Maintenance Task (10-Minute Cap)
Point your local editor (Cursor, Cline, Continue, Aider, or the built-in `http://127.0.0.1:8080` chat UI) at your local server and complete **one bounded bug-fix + unit-test task** in a small local Python/JS repo of your choice (or a fresh failing test in this repo's `benchmarks/tests/`):
- **Done =** failing unit test reproduces → local model proposes a patch → test suite passes before the 10-minute deadline.
- Record: **(a)** passed by deadline (`yes/no`), **(b)** retries needed, **(c)** first-visible-token feel, **(d)** any swap/UI sluggishness.

### Step 5: Submit Sanitized Receipt & Friction Notes
Open a GitHub Issue on [`natefriedman/macos-local-llm-recipes/issues`](https://github.com/natefriedman/macos-local-llm-recipes/issues) pasting:
- Your `my-mac-receipt.json` (contains only chip, RAM GB, macOS version, speeds, and `vm_stat` swap-out bytes — zero hostnames or personal paths)
- Total install-to-first-reply minutes & exact step where you got stuck (if any)
- Bounded maintenance task outcome (`pass/fail` + retries)
