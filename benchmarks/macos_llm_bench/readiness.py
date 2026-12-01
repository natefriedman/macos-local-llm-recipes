"""Standalone 6-gate macOS readiness check for any OpenAI-compatible local server.

Inspired by the 6-gate qualification rigor pioneered by Sybil Solutions
(https://github.com/sybil-solutions/local-ai-registry), implemented cleanly as a
self-contained check with zero external repository dependencies:
  1. load               — /v1/models responds and reports a served model ID
  2. chat               — clean conversational completion without garbage/errors
  3. reasoning          — separate reasoning extraction or clean structured answer
  4. tools              — valid OpenAI tool-calling round-trip with exact arguments
  5. long_context       — multi-needle recall embedded inside a long prompt
  6. speed              — sustained client-side SSE decode >= min_decode_tps (default 15.0)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .client import chat_completion, detect_model, stream_chat_completion
from .telemetry import get_hardware_summary, sample_memory

_FILLER_SENTENCES = [
    "Operational audit log entry documenting routine thermal balance and storage maintenance across Apple Silicon nodes.",
    "Quarterly infrastructure review confirming unified memory stability, clean virtual memory counters, and nominal SSD throughput.",
    "Telemetry checkpoint verifying predictable streaming latency, deterministic seed handling, and responsive local socket I/O.",
    "Engineering ledger note summarizing build reproducibility, checksum verification, and isolated virtual environment state.",
]

_TOOL_DEF = [
    {
        "type": "function",
        "function": {
            "name": "lookup_flight_gate",
            "description": "Look up the departure gate and status for a flight number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "flight_code": {"type": "string", "description": "Airline flight code, e.g. AA104"},
                    "airport": {"type": "string", "description": "3-letter IATA airport code, e.g. SFO"},
                },
                "required": ["flight_code", "airport"],
            },
        },
    }
]


def _speed_feel(tps: float) -> str:
    if tps >= 140:
        return "blink-and-it's-done"
    if tps >= 60:
        return "instant streaming"
    if tps >= 30:
        return "faster than reading"
    if tps >= 15:
        return "comfortable reading pace"
    return "slow (<15 tok/s floor)"


def build_long_context_prompt(target_tokens: int) -> tuple[str, list[str]]:
    """Build a deterministic 3-needle long-context prompt (~4 chars/token)."""
    needles = [
        ("ALPHA_CODE", "CEDAR-7429"),
        ("BETA_CODE", "QUARTZ-3185"),
        ("GAMMA_CODE", "ORBIT-9061"),
    ]
    approx_chars = max(2000, int(target_tokens * 3.6))
    segment_chars = approx_chars // 4

    def _filler(n_chars: int, offset: int) -> str:
        chunks = []
        total = 0
        i = offset
        while total < n_chars:
            s = f"[LOG-{i:05d}] {_FILLER_SENTENCES[i % len(_FILLER_SENTENCES)]}\n"
            chunks.append(s)
            total += len(s)
            i += 1
        return "".join(chunks)

    parts = [
        "You will read a long operational log containing three verification codes (ALPHA_CODE, BETA_CODE, GAMMA_CODE). "
        "At the end, return all three codes verbatim.\n\n",
        _filler(segment_chars, 0),
        f"\nCRITICAL RECORD: {needles[0][0]} = {needles[0][1]}\n\n",
        _filler(segment_chars, 5000),
        f"\nCRITICAL RECORD: {needles[1][0]} = {needles[1][1]}\n\n",
        _filler(segment_chars, 10000),
        f"\nCRITICAL RECORD: {needles[2][0]} = {needles[2][1]}\n\n",
        _filler(segment_chars, 15000),
        "\nQuestion: List the exact values of ALPHA_CODE, BETA_CODE, and GAMMA_CODE from the log above.",
    ]
    return "".join(parts), [v for _, v in needles]


def run_readiness(
    base_url: str,
    *,
    model: str | None = None,
    context_tokens: int = 16384,
    min_decode_tps: float = 15.0,
    require_reasoning: bool = True,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Run all 6 standalone readiness gates and return a structured scorecard."""
    mem_before = sample_memory()
    gates: dict[str, dict[str, Any]] = {}

    # Gate 1: load
    try:
        served = model or detect_model(base_url)
        gates["load"] = {"passed": True, "model": served}
    except Exception as exc:
        gates["load"] = {"passed": False, "error": str(exc)}
        return {
            "passed_count": 0,
            "total_gates": 6,
            "all_passed": False,
            "gates": gates,
            "hardware": get_hardware_summary(),
        }

    # Gate 2: clean chat
    try:
        r_chat = chat_completion(
            base_url,
            served,
            [{"role": "user", "content": "Reply with one clear sentence explaining what unified memory is on a Mac."}],
            max_tokens=512,
            temperature=0.6,
        )
        ok_chat = len(r_chat["content"].strip()) >= 20 and r_chat["finish_reason"] in ("stop", "length", None)
        gates["chat"] = {
            "passed": ok_chat,
            "wall_s": r_chat["wall_s"],
            "chars": len(r_chat["content"].strip()),
            "finish_reason": r_chat["finish_reason"],
        }
    except Exception as exc:
        gates["chat"] = {"passed": False, "error": str(exc)}

    # Gate 3: separate reasoning
    try:
        r_reason = chat_completion(
            base_url,
            served,
            [{"role": "user", "content": "A train travels 90 miles in 1.5 hours. What is its average speed in mph? End with FINAL: <number>."}],
            max_tokens=2048,
            temperature=0.6,
        )
        has_separate = len(r_reason["reasoning"].strip()) > 0
        answer_ok = bool(re.search(r"\b60\b", r_reason["content"]))
        passed_reason = (has_separate and answer_ok) if require_reasoning else answer_ok
        gates["reasoning"] = {
            "passed": passed_reason,
            "separate_reasoning_chars": len(r_reason["reasoning"].strip()),
            "answer_correct": answer_ok,
            "wall_s": r_reason["wall_s"],
        }
    except Exception as exc:
        gates["reasoning"] = {"passed": False, "error": str(exc)}

    # Gate 4: tool calling
    try:
        r_tool = chat_completion(
            base_url,
            served,
            [{"role": "user", "content": "Check the departure gate for flight UA418 out of SFO using the available tool."}],
            tools=_TOOL_DEF,
            max_tokens=1024,
            temperature=0.2,
        )
        calls = r_tool["tool_calls"]
        tool_ok = False
        parsed_args: dict[str, Any] = {}
        if calls:
            fn = (calls[0].get("function") or {})
            name = fn.get("name")
            raw_args = fn.get("arguments") or "{}"
            parsed_args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            tool_ok = (
                name == "lookup_flight_gate"
                and str(parsed_args.get("flight_code", "")).upper().replace(" ", "") == "UA418"
                and str(parsed_args.get("airport", "")).upper() == "SFO"
            )
        gates["tools"] = {
            "passed": tool_ok,
            "tool_calls_count": len(calls),
            "parsed_args": parsed_args,
            "wall_s": r_tool["wall_s"],
        }
    except Exception as exc:
        gates["tools"] = {"passed": False, "error": str(exc)}

    # Gate 5: long-context 3-needle recall
    try:
        lc_prompt, needles = build_long_context_prompt(context_tokens)
        r_lc = stream_chat_completion(
            base_url,
            served,
            [{"role": "user", "content": lc_prompt}],
            max_tokens=1024,
            temperature=0.3,
            timeout_s=600.0,
        )
        found = [n for n in needles if n in r_lc["content"]]
        gates["long_context"] = {
            "passed": len(found) == len(needles),
            "target_context_tokens": context_tokens,
            "actual_prompt_tokens": r_lc["prompt_tokens"],
            "needles_found": f"{len(found)}/{len(needles)}",
            "ttft_s": r_lc["ttft_s"],
            "prefill_tps": r_lc["prefill_tps"],
            "lc_decode_tps": r_lc["decode_tps"],
        }
    except Exception as exc:
        gates["long_context"] = {"passed": False, "error": str(exc)}

    # Gate 6: sustained decode speed
    try:
        r_spd = stream_chat_completion(
            base_url,
            served,
            [
                {
                    "role": "user",
                    "content": (
                        "Write a clear 350-word technical explanation of how Apple Silicon unified memory "
                        "benefits local LLM inference compared to discrete PCIe GPUs."
                    ),
                }
            ],
            max_tokens=1024,
            temperature=0.6,
            timeout_s=240.0,
        )
        tps = float(r_spd["decode_tps"])
        gates["speed"] = {
            "passed": tps >= min_decode_tps and r_spd["completion_tokens"] >= 64,
            "decode_tps": tps,
            "min_decode_tps": min_decode_tps,
            "plain_english_feel": _speed_feel(tps),
            "completion_tokens": r_spd["completion_tokens"],
            "ttft_s": r_spd["ttft_s"],
            "wall_s": r_spd["wall_s"],
        }
    except Exception as exc:
        gates["speed"] = {"passed": False, "error": str(exc)}

    mem_after = sample_memory()
    passed_count = sum(1 for g in gates.values() if g.get("passed"))
    swap_delta_mib = round(max(0.0, mem_after["swap_used_mib"] - mem_before["swap_used_mib"]), 2)

    report = {
        "suite": "macos-llm-bench 6-gate readiness",
        "model": served,
        "passed_count": passed_count,
        "total_gates": 6,
        "all_passed": passed_count == 6,
        "swap_growth_mib": swap_delta_mib,
        "hardware": get_hardware_summary(),
        "gates": gates,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
