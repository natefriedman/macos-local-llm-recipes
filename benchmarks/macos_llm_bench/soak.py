"""Endurance soak, macOS swap-growth guard, and warm prefix-cache replay test."""

from __future__ import annotations

import json
import statistics
import time
from pathlib import Path
from typing import Any

from .client import detect_model, stream_chat_completion
from .readiness import build_long_context_prompt
from .telemetry import get_hardware_summary, sample_memory


def run_soak(
    base_url: str,
    *,
    model: str | None = None,
    minutes: float = 10.0,
    context_tokens: int = 16384,
    max_swap_growth_mib: float = 128.0,
    prefix_cache_replay: bool = False,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Run repeated long-context requests for `minutes`, tracking speed drift, recall, and macOS swap growth."""
    served = model or detect_model(base_url)
    mem_start = sample_memory()
    prompt_base, needles = build_long_context_prompt(context_tokens)

    deadline = time.monotonic() + max(0.5, minutes) * 60.0
    iterations: list[dict[str, Any]] = []
    idx = 0
    swap_tripped = False

    while True:
        idx += 1
        # Keep identical prefix when testing prefix-cache warm replay; vary suffix to verify real generation.
        suffix = f"\n[Turn {idx}] Return all three codes verbatim and append TURN={idx}."
        prompt = prompt_base + suffix
        t0 = time.monotonic()
        try:
            res = stream_chat_completion(
                base_url,
                served,
                [{"role": "user", "content": prompt}],
                max_tokens=512,
                temperature=0.3,
                timeout_s=300.0,
            )
            recall_ok = all(n in res["content"] for n in needles)
            ok = recall_ok and res["completion_tokens"] > 0
            err = None
        except Exception as exc:
            res = {"ttft_s": None, "decode_tps": None, "prefill_tps": None, "wall_s": round(time.monotonic() - t0, 3), "prompt_tokens": None}
            recall_ok = False
            ok = False
            err = str(exc)

        mem_now = sample_memory()
        swap_delta = round(max(0.0, mem_now["swap_used_mib"] - mem_start["swap_used_mib"]), 2)
        iterations.append({
            "turn": idx,
            "ok": ok,
            "recall_ok": recall_ok,
            "ttft_s": res["ttft_s"],
            "decode_tps": res["decode_tps"],
            "prefill_tps": res["prefill_tps"],
            "prompt_tokens": res["prompt_tokens"],
            "wall_s": res["wall_s"],
            "swap_growth_mib": swap_delta,
            "error": err,
        })

        if swap_delta > max_swap_growth_mib:
            swap_tripped = True
            break
        if prefix_cache_replay and idx >= 3:
            break
        if time.monotonic() >= deadline:
            break

    decode_vals = [x["decode_tps"] for x in iterations if x["decode_tps"]]
    ttft_vals = [x["ttft_s"] for x in iterations if x["ttft_s"] is not None]
    max_swap = max((x["swap_growth_mib"] for x in iterations), default=0.0)
    all_ok = all(x["ok"] for x in iterations) and not swap_tripped

    report: dict[str, Any] = {
        "suite": "macos-llm-bench prefix-cache-replay" if prefix_cache_replay else "macos-llm-bench endurance-soak",
        "model": served,
        "target_minutes": minutes,
        "context_tokens": context_tokens,
        "turns_completed": len(iterations),
        "turns_passed": sum(1 for x in iterations if x["ok"]),
        "passed": all_ok,
        "swap_guard_tripped": swap_tripped,
        "max_swap_growth_mib": max_swap,
        "median_decode_tps": round(statistics.median(decode_vals), 2) if decode_vals else None,
        "median_ttft_s": round(statistics.median(ttft_vals), 3) if ttft_vals else None,
        "hardware": get_hardware_summary(),
        "iterations": iterations,
    }
    if prefix_cache_replay and len(ttft_vals) >= 2 and ttft_vals[1] > 0:
        report["cold_ttft_s"] = ttft_vals[0]
        report["warm_ttft_s"] = ttft_vals[1]
        report["warm_speedup_x"] = round(ttft_vals[0] / ttft_vals[1], 2)

    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
