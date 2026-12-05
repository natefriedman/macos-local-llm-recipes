"""OpenAI-compatible HTTP & SSE streaming client with uniform client-side timing."""

from __future__ import annotations

import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

HTTP_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def normalize_base_url(base_url: str) -> str:
    """Return base URL without trailing slash or trailing /v1."""
    url = base_url.strip().rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    return url.rstrip("/")


def detect_model(base_url: str, timeout_s: float = 15.0) -> str:
    """Query /v1/models and return the first served model ID."""
    root = normalize_base_url(base_url)
    req = urllib.request.Request(f"{root}/v1/models", headers={"Accept": "application/json"})
    with HTTP_OPENER.open(req, timeout=timeout_s) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    models = payload.get("data") or []
    if not models:
        raise RuntimeError(f"Server at {root}/v1/models returned no models.")
    return str(models[0]["id"])


def chat_completion(
    base_url: str,
    model: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int = 1024,
    temperature: float | None = None,
    tools: list[dict[str, Any]] | None = None,
    extra_body: dict[str, Any] | None = None,
    timeout_s: float = 180.0,
) -> dict[str, Any]:
    """Run a non-streaming /v1/chat/completions call and return parsed payload + timing."""
    root = normalize_base_url(base_url)
    body: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        body["temperature"] = temperature
    if tools is not None:
        body["tools"] = tools
        body["tool_choice"] = "auto"
    if extra_body:
        body.update(extra_body)

    req = urllib.request.Request(
        f"{root}/v1/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.monotonic()
    with HTTP_OPENER.open(req, timeout=timeout_s) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    wall_s = time.monotonic() - t0
    choice = (data.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    usage = data.get("usage") or {}
    content = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    return {
        "content": content,
        "reasoning": reasoning,
        "tool_calls": msg.get("tool_calls") or [],
        "finish_reason": choice.get("finish_reason"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
        "wall_s": round(wall_s, 3),
        "raw": data,
    }


def stream_chat_completion(
    base_url: str,
    model: str,
    messages: list[dict[str, Any]],
    *,
    max_tokens: int = 1024,
    temperature: float | None = None,
    extra_body: dict[str, Any] | None = None,
    timeout_s: float = 300.0,
) -> dict[str, Any]:
    """Uniform client-side SSE streaming timer measuring TTFT, wall time, and decode tok/s."""
    root = normalize_base_url(base_url)
    parsed = urllib.parse.urlparse(root)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    prefix = parsed.path.rstrip("/")

    body: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    if temperature is not None:
        body["temperature"] = temperature
    if extra_body:
        body.update(extra_body)

    conn_cls = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
    conn = conn_cls(host, port, timeout=timeout_s)

    content_parts: list[str] = []
    reasoning_parts: list[str] = []
    finish_reason: str | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    sse_chunks = 0
    t_first: float | None = None
    t_first_visible: float | None = None
    t_last: float | None = None

    t0 = time.monotonic()
    try:
        conn.request(
            "POST",
            f"{prefix}/v1/chat/completions",
            body=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
        )
        resp = conn.getresponse()
        if resp.status != 200:
            err_body = resp.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"HTTP {resp.status} from {root}/v1/chat/completions: {err_body}")

        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="replace").strip()
            if not line or not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                evt = json.loads(payload)
            except json.JSONDecodeError:
                continue

            usage = evt.get("usage")
            if isinstance(usage, dict):
                if usage.get("prompt_tokens") is not None:
                    prompt_tokens = int(usage["prompt_tokens"])
                if usage.get("completion_tokens") is not None:
                    completion_tokens = int(usage["completion_tokens"])

            choices = evt.get("choices") or []
            if not choices:
                continue
            ch = choices[0]
            if ch.get("finish_reason"):
                finish_reason = str(ch["finish_reason"])
            delta = ch.get("delta") or {}
            c = delta.get("content") or ""
            r = delta.get("reasoning_content") or delta.get("reasoning") or ""
            if c or r:
                now = time.monotonic()
                if t_first is None:
                    t_first = now
                t_last = now
                sse_chunks += 1
                if c:
                    if t_first_visible is None:
                        t_first_visible = now
                    content_parts.append(c)
                if r:
                    reasoning_parts.append(r)
    finally:
        conn.close()

    t_end = time.monotonic()
    wall_s = t_end - t0
    ttft_s = (t_first - t0) if t_first is not None else wall_s
    visible_ttft_s = (t_first_visible - t0) if t_first_visible is not None else None
    gen_s = (t_last - t_first) if (t_first is not None and t_last is not None and t_last > t_first) else max(wall_s - ttft_s, 1e-6)
    tok_count = completion_tokens if completion_tokens is not None else sse_chunks
    decode_tps = (max(tok_count - 1, 1) / gen_s) if tok_count > 1 and gen_s > 0.01 else 0.0
    prefill_tps = (prompt_tokens / ttft_s) if (prompt_tokens and ttft_s > 0.01) else None

    return {
        "content": "".join(content_parts),
        "reasoning": "".join(reasoning_parts),
        "finish_reason": finish_reason,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": tok_count,
        "sse_chunks": sse_chunks,
        "wall_s": round(wall_s, 3),
        "ttft_s": round(ttft_s, 3),
        "visible_ttft_s": round(visible_ttft_s, 3) if visible_ttft_s is not None else None,
        "gen_s": round(gen_s, 3),
        "decode_tps": round(decode_tps, 2),
        "prefill_tps": round(prefill_tps, 1) if prefill_tps is not None else None,
    }
