"""Thin read-only `macos-llm-bench check` command for inspecting any running local LLM server.

Never starts servers, never installs packages, never requires sudo, and never executes
model-written code. Tests whatever OpenAI-compatible server the user already has running
(Ollama, LM Studio, oMLX, llama.cpp, llama.app, mlx-serve, Splash, TensorFold) across
four honest checks:
  1. Visible Answers & First Visible Token (catches silent thinking-budget cutoffs)
  2. Structured Tool Calling
  3. Same-Pass Context Recall & Sustained Speed (median + range + pass count)
  4. macOS `vm_stat` Swap-Out Bytes (<= 128 MiB threshold)
"""

from __future__ import annotations

import datetime as dt
import json
import statistics
import urllib.request
from pathlib import Path
from typing import Any

from .client import HTTP_OPENER, chat_completion, detect_model, normalize_base_url, stream_chat_completion
from .telemetry import get_hardware_summary, sample_memory

DEFAULT_LOCAL_ENDPOINTS: tuple[tuple[str, str], ...] = (
    ("ollama", "http://127.0.0.1:11434"),
    ("lmstudio", "http://127.0.0.1:1234"),
    ("llama.cpp / oMLX / llama.app", "http://127.0.0.1:8080"),
    ("oMLX / local (8000)", "http://127.0.0.1:8000"),
)

_TOOL_SPEC = [
    {
        "type": "function",
        "function": {
            "name": "lookup_flight_gate",
            "description": "Look up the departure gate for a commercial flight at an airport.",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_code": {"type": "string"},
                    "airport": {"type": "string"},
                },
                "required": ["flight_code", "airport"],
            },
        },
    }
]


def recommend_tier_for_memory(memory_gb: int | None) -> str:
    if not memory_gb:
        return "16gb"
    if memory_gb <= 10:
        return "8gb"
    if memory_gb <= 18:
        return "16gb"
    if memory_gb <= 26:
        return "24gb"
    if memory_gb <= 40:
        return "32gb-36gb"
    if memory_gb <= 72:
        return "48gb-64gb"
    return "128gb"


def default_wired_budget_gib(memory_gb: int | None) -> float | None:
    if not memory_gb:
        return None
    # macOS reserves ~33% on <=24 GB Macs and ~25% on >=32 GB Macs by default
    frac = 2.0 / 3.0 if memory_gb <= 24 else 0.75
    return round(memory_gb * frac, 1)


def detect_running_servers(
    endpoints: tuple[tuple[str, str], ...] = DEFAULT_LOCAL_ENDPOINTS,
    *,
    timeout_s: float = 1.2,
) -> list[dict[str, Any]]:
    """Probe common localhost OpenAI-compatible ports without mutating anything."""
    found: list[dict[str, Any]] = []
    for label, base in endpoints:
        url = f"{normalize_base_url(base)}/v1/models"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        try:
            with HTTP_OPENER.open(req, timeout=timeout_s) as resp:
                if resp.status != 200:
                    continue
                payload = json.loads(resp.read().decode("utf-8"))
                models = [str(m.get("id")) for m in (payload.get("data") or []) if m.get("id")]
                if models:
                    found.append({
                        "label": label,
                        "base_url": f"{normalize_base_url(base)}/v1",
                        "models": models,
                    })
        except Exception:
            continue
    return found


def _swap_out_delta_mib(before: dict[str, Any], after: dict[str, Any]) -> float:
    psize = int(after.get("page_size_bytes") or before.get("page_size_bytes") or 16384)
    delta_pages = max(0, int(after.get("swapouts") or 0) - int(before.get("swapouts") or 0))
    return round((delta_pages * psize) / (1024.0 * 1024.0), 2)


def _range_summary(vals: list[float]) -> dict[str, Any] | None:
    if not vals:
        return None
    s = sorted(vals)
    return {
        "median": round(statistics.median(s), 2),
        "min": round(s[0], 2),
        "max": round(s[-1], 2),
        "n": len(s),
    }


def _build_needle_prompt(context_tokens: int) -> str:
    # Keep prompt proportionate (~0.75 words/token) while staying responsive for quick checks
    target_words = max(220, min(int(context_tokens * 0.45), 9000))
    chunks = [f"entry_{i:04d}=code_{(i * 19) % 991}" for i in range(target_words)]
    n = len(chunks)
    p1 = " ".join(chunks[: n // 3])
    p2 = " ".join(chunks[n // 3 : (2 * n) // 3])
    p3 = " ".join(chunks[(2 * n) // 3 :])
    return (
        f"Log excerpt:\n{p1}\nALPHA_CODE=CEDAR-7429\n{p2}\nBETA_CODE=QUARTZ-3185\n{p3}\n\n"
        "Line 1: output `ALPHA_CODE=CEDAR-7429 BETA_CODE=QUARTZ-3185` verbatim. "
        "Then write 4 short bullet points explaining why unified memory bandwidth governs local LLM decode speed."
    )


def run_check(
    base_url: str | None = None,
    *,
    model: str | None = None,
    context_tokens: int = 8192,
    passes: int = 2,
    min_decode_tps: float = 15.0,
    max_swap_out_mib: float = 128.0,
    detect_only: bool = False,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Run read-only hardware + running-server diagnostics without starting servers or executing model code."""
    hw = get_hardware_summary()
    mem_before = sample_memory()
    tier = recommend_tier_for_memory(hw.get("memory_gb"))
    wired_gib = default_wired_budget_gib(hw.get("memory_gb"))
    detected = detect_running_servers() if (detect_only or base_url is None) else []

    base_report: dict[str, Any] = {
        "schema_version": "1.0",
        "tool": "macos-llm-bench check",
        "checked_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "read_only": True,
        "executes_model_code": False,
        "hardware": {
            **hw,
            "default_wired_budget_gib": wired_gib,
            "free_disk_gib": mem_before.get("free_disk_gib"),
            "recommended_tier": tier,
        },
        "detected_servers": detected,
    }

    if detect_only:
        base_report["status"] = "detected" if detected else "no_server_detected"
        if out_path:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(base_report, indent=2) + "\n", encoding="utf-8")
        return base_report

    target_url = base_url
    if target_url is None:
        if not detected:
            base_report["status"] = "no_server_detected"
            base_report["advice"] = [
                "No running OpenAI-compatible server found on localhost ports 11434, 1234, 8080, or 8000.",
                "Start Ollama, LM Studio, oMLX, llama.app, or a recipe ./launch.sh, then re-run `macos-llm-bench check`.",
                f"For your Mac ({hw.get('memory_gb') or '?'} GB), see recipes/{tier}/README.md.",
            ]
            if out_path:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(json.dumps(base_report, indent=2) + "\n", encoding="utf-8")
            return base_report
        target_url = detected[0]["base_url"]

    root_url = normalize_base_url(target_url)
    served = model or detect_model(root_url)
    advice: list[str] = []

    # 1. Visible answer + First Visible Token + thinking-budget check (streamed)
    chat_turns = 0
    visible_turns = 0
    truncated_turns = 0
    visible_ttft_samples: list[float] = []

    chat_turns += 1
    r_math = stream_chat_completion(
        root_url,
        served,
        [
            {
                "role": "user",
                "content": "A cyclist rides 90 miles in 1.5 hours. Compute the average speed in mph and end with FINAL: <number>.",
            }
        ],
        max_tokens=2048,
        temperature=0.2,
    )
    math_content = str(r_math.get("content") or "").strip()
    math_reasoning = str(r_math.get("reasoning") or "").strip()
    if math_content:
        visible_turns += 1
    if r_math.get("visible_ttft_s") is not None:
        visible_ttft_samples.append(float(r_math["visible_ttft_s"]))
    elif math_content and r_math.get("ttft_s") is not None:
        visible_ttft_samples.append(float(r_math["ttft_s"]))
    if r_math.get("finish_reason") == "length":
        truncated_turns += 1
    math_ok = bool(math_content and "60" in math_content)

    # 2. Structured tool calling check (non-streamed, read-only)
    r_tool = chat_completion(
        root_url,
        served,
        [{"role": "user", "content": "Check the gate for flight UA418 at airport SFO."}],
        tools=_TOOL_SPEC,
        max_tokens=512,
        temperature=0.0,
    )
    tools_ok = False
    for tc in r_tool.get("tool_calls") or []:
        fn = tc.get("function") or {}
        if fn.get("name") == "lookup_flight_gate":
            try:
                args = json.loads(fn.get("arguments") or "{}")
                if args.get("flight_code") == "UA418" and args.get("airport") == "SFO":
                    tools_ok = True
            except ValueError:
                pass

    # 3. Same-pass context recall + speed across N passes
    needle_prompt = _build_needle_prompt(context_tokens)
    pass_rows: list[dict[str, Any]] = []
    decode_vals: list[float] = []
    prefill_vals: list[float] = []
    recall_hits = 0

    for idx in range(1, max(1, passes) + 1):
        chat_turns += 1
        r_ctx = stream_chat_completion(
            root_url,
            served,
            [{"role": "user", "content": needle_prompt}],
            max_tokens=1024,
            temperature=0.2,
        )
        txt = str(r_ctx.get("content") or "").strip()
        if txt:
            visible_turns += 1
        if r_ctx.get("finish_reason") == "length":
            truncated_turns += 1
        v_ttft = r_ctx.get("visible_ttft_s")
        if v_ttft is None and txt:
            v_ttft = r_ctx.get("ttft_s")
        if v_ttft is not None:
            visible_ttft_samples.append(float(v_ttft))

        recalled = ("CEDAR-7429" in txt) and ("QUARTZ-3185" in txt)
        if recalled:
            recall_hits += 1
        if r_ctx.get("decode_tps"):
            decode_vals.append(float(r_ctx["decode_tps"]))
        if r_ctx.get("prefill_tps"):
            prefill_vals.append(float(r_ctx["prefill_tps"]))

        pass_rows.append({
            "pass": idx,
            "recalled_needles": recalled,
            "has_visible_content": bool(txt),
            "finish_reason": r_ctx.get("finish_reason"),
            "prompt_tokens": r_ctx.get("prompt_tokens"),
            "completion_tokens": r_ctx.get("completion_tokens"),
            "ttft_s": r_ctx.get("ttft_s"),
            "visible_ttft_s": v_ttft,
            "decode_tps": r_ctx.get("decode_tps"),
            "prefill_tps": r_ctx.get("prefill_tps"),
        })

    mem_after = sample_memory()
    swap_out_mib = _swap_out_delta_mib(mem_before, mem_after)
    swap_out_ok = swap_out_mib <= max_swap_out_mib

    visible_answers_ok = chat_turns > 0 and visible_turns == chat_turns and math_ok
    context_ok = recall_hits == len(pass_rows) and len(pass_rows) > 0
    decode_summary = _range_summary(decode_vals)
    prefill_summary = _range_summary(prefill_vals)
    first_visible_summary = _range_summary(visible_ttft_samples)
    speed_ok = bool(decode_summary and decode_summary["median"] >= min_decode_tps)

    if not visible_answers_ok:
        if math_reasoning and not math_content:
            advice.append(
                "Model spent its entire output budget in thinking/reasoning with empty visible `content`. "
                "Add a server-side budget (`--reasoning-budget 2048` in llama.cpp or `thinking_budget_tokens: 2048` in oMLX)."
            )
        elif truncated_turns > 0:
            advice.append(
                f"{truncated_turns} turn(s) hit max_tokens (`finish_reason=length`). Cap `<think>` tokens to prevent silent cutoffs."
            )
    if not tools_ok:
        advice.append(
            "OpenAI tool calling did not return valid `lookup_flight_gate` JSON arguments. Check `--jinja` / chat template flags."
        )
    if not context_ok:
        advice.append(
            f"Context recall missed needles at target {context_tokens} tokens. Stock tools like Ollama default to 4K context unless raised explicitly."
        )
    if not swap_out_ok:
        advice.append(
            f"macOS swapped out {swap_out_mib:.1f} MiB (limit {max_swap_out_mib:.1f} MiB). Shrink context/KV quant (`-ctk q4_0 -ctv q4_0` or TQ4) or pick a smaller tier model."
        )
    if hw.get("on_ac_power") is False:
        advice.append("Running on battery power — plug into AC power for full Apple Silicon GPU clocks.")

    all_passed = bool(visible_answers_ok and tools_ok and context_ok and speed_ok and swap_out_ok)
    result = {
        **base_report,
        "status": "passed" if all_passed else "issues_found",
        "endpoint": f"{root_url}/v1",
        "model": served,
        "requested_context_tokens": context_tokens,
        "checks": {
            "visible_answers_ok": visible_answers_ok,
            "tools_ok": tools_ok,
            "context_ok": context_ok,
            "speed_ok": speed_ok,
            "swap_out_ok": swap_out_ok,
        },
        "visible_turns": visible_turns,
        "total_chat_turns": chat_turns,
        "truncated_turns": truncated_turns,
        "first_visible_token_s": first_visible_summary,
        "decode_tps": decode_summary,
        "prefill_tps": prefill_summary,
        "swap_out_mib": swap_out_mib,
        "max_swap_out_mib": max_swap_out_mib,
        "passes": pass_rows,
        "advice": advice,
    }
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def format_check_report(report: dict[str, Any]) -> str:
    """Format a concise plain-English terminal summary for `macos-llm-bench check`."""
    hw = report.get("hardware") or {}
    lines = [
        f"macos-llm-bench check (read-only · zero code execution)",
        f"Hardware: {hw.get('chip', 'Apple Silicon')} | {hw.get('memory_gb') or '?'} GB RAM "
        f"(default GPU cap ~{hw.get('default_wired_budget_gib') or '?'} GiB) | macOS {hw.get('macos_version') or '?'} | "
        f"AC={hw.get('on_ac_power')} | Tier: recipes/{hw.get('recommended_tier', '16gb')}/",
    ]
    if report.get("status") in ("detected", "no_server_detected"):
        servers = report.get("detected_servers") or []
        if servers:
            lines.append(f"Detected {len(servers)} running local server(s):")
            for s in servers:
                lines.append(f"  - {s['label']} @ {s['base_url']} (models: {', '.join(s['models'][:4])})")
        else:
            lines.append("Detected 0 running local OpenAI-compatible servers.")
        for tip in report.get("advice") or []:
            lines.append(f"  Tip: {tip}")
        return "\n".join(lines)

    checks = report.get("checks") or {}
    badge = lambda ok: "PASS" if ok else "FAIL"
    dec = report.get("decode_tps") or {}
    pref = report.get("prefill_tps") or {}
    fvt = report.get("first_visible_token_s") or {}

    lines.append(f"Endpoint: {report.get('endpoint')} | Model: {report.get('model')}")
    lines.append(
        f"  [{badge(checks.get('visible_answers_ok'))}] Visible Answers: "
        f"{report.get('visible_turns')}/{report.get('total_chat_turns')} clean visible turns "
        f"(first visible token median: {fvt.get('median', '?')}s, truncations: {report.get('truncated_turns', 0)})"
    )
    lines.append(f"  [{badge(checks.get('tools_ok'))}] Tool Calling: OpenAI function schema structured args")
    lines.append(
        f"  [{badge(checks.get('context_ok') and checks.get('speed_ok'))}] Context & Same-Pass Speed "
        f"(n={dec.get('n', 0)} passes @ target {report.get('requested_context_tokens')} tok): "
        f"decode med {dec.get('median', '?')} tok/s ({dec.get('min', '?')}-{dec.get('max', '?')}), "
        f"prefill med {pref.get('median', '?')} tok/s"
    )
    lines.append(
        f"  [{badge(checks.get('swap_out_ok'))}] Memory / Swap-Out (`vm_stat`): "
        f"{report.get('swap_out_mib', 0.0):.1f} MiB (limit <= {report.get('max_swap_out_mib', 128.0):.0f} MiB)"
    )
    lines.append(f"Verdict: {'PASS (all 4 checks clean)' if report.get('status') == 'passed' else 'ISSUES FOUND'}")
    for tip in report.get("advice") or []:
        lines.append(f"  -> {tip}")
    return "\n".join(lines)
