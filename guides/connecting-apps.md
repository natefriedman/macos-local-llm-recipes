# Connecting Your Apps to a Local Mac Server

Every recipe in this repository exposes a standard **OpenAI-compatible HTTP API** on `http://127.0.0.1:<PORT>/v1` (default `8080` in our quickstart launchers). That means almost any chat UI, coding editor, CLI agent, or Python script works out of the box.

---

## 1. Easiest Option: Built-In Web UI (Zero Extra Apps!)

If you launch a `llama.cpp` recipe **without** `--no-ui` (our `launch.sh` scripts keep the Web UI **enabled** by default unless you pass `--headless`!), simply open:

> **[http://127.0.0.1:8080](http://127.0.0.1:8080)** in Safari, Chrome, or Firefox.

You immediately get:
- Streaming chat with syntax-highlighted code blocks
- Collapsible `<think>` reasoning panels
- Live tokens/sec counter under every message
- Image drag-and-drop (for vision models like `LFM3-VL-2B` or `Gemma 4`)

`oMLX` also ships with a clean admin/chat UI when you omit `--headless` (or connect any OpenAI client when running `--headless`).

---

## 2. 30-Second Smoke Test (Verify Speed, Reasoning & Tools)

With your server running on port `8080`, verify what model name it serves:
```bash
curl -s http://127.0.0.1:8080/v1/models | python3 -m json.tool
```

Send a quick test message (replace `MODEL_NAME` with the `id` from above):
```bash
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "MODEL_NAME",
    "messages": [{"role": "user", "content": "Explain Apple Silicon unified memory in two crisp sentences."}],
    "max_tokens": 256
  }' | python3 -m json.tool
```

Want a full automated verification (chat + separate reasoning + tool calling + long context + speed)? Run our standalone readiness check:
```bash
macos-llm-bench readiness --base-url http://127.0.0.1:8080/v1 --context-tokens 16384
```

---

## 3. Popular Mac Chat & Coding Apps

### Open WebUI (ChatGPT-style desktop/web interface for all engines)
Point Open WebUI's **OpenAI API Base URL** to:
- `http://127.0.0.1:8080/v1` (or `http://host.docker.internal:8080/v1` if running Open WebUI inside Docker)
- **API Key:** `local` (any non-empty string)

### Cursor / Cline / Continue / Roo Code (VS Code & IDE Coding)
Add a custom OpenAI-compatible provider:
- **Base URL:** `http://127.0.0.1:8080/v1`
- **API Key:** `local`
- **Model ID:** exact model alias from `/v1/models` (e.g., `Groot-19B-A3B` or `Qwen3.8-Flash-Next-oQ4e-mtp`)
- **Context length:** match the recipe (`131072` or `262144`)
- **Tool calling:** enabled (every recommended recipe in this repo passed multi-turn tool calling!)

### Claude Code / OpenCode / Aider (Terminal Coding Agents)
- **Aider:**
  ```bash
  export OPENAI_API_BASE=http://127.0.0.1:8080/v1
  export OPENAI_API_KEY=local
  aider --model openai/Groot-19B-A3B
  ```
- **OpenCode / Anthropic-compatible clients:** `oMLX` and recent `llama-server` builds support OpenAI endpoints natively (and `/v1/messages` where enabled); check your recipe's engine guide in [`engines/`](../engines/README.md).

### Python (Standard `openai` SDK or stdlib)
```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8080/v1", api_key="local")
resp = client.chat.completions.create(
    model="Groot-19B-A3B",
    messages=[{"role": "user", "content": "Write a fast LRU cache in Python."}],
    temperature=0.7,
    max_tokens=2048,
)
print(resp.choices[0].message.content)
```

---

## 4. Don't Forget Thinking Budgets & Sampling!

Some chat clients override the server's defaults with `temperature: 0` or low `max_tokens`.
- Keep `max_tokens` generous (`4096–8192`) so reasoning models have room for both `<think>` and the visible answer.
- Set the **thinking budget on the server** (`2048` on 16 GB models, `3072` on frontier models) so every connected client automatically gets the accuracy and latency boost!
- On **Gemma 4**, never set `temperature=0` — use `temperature=1.0, top_p=0.95, top_k=64`.
