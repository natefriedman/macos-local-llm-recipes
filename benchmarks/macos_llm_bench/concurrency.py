"""Interactive 2-client head-of-line TTFT probe and N-client parallel streaming shootout."""

from __future__ import annotations

import concurrent.futures
import json
import statistics
import time
from pathlib import Path
from typing import Any

from .client import detect_model, stream_chat_completion
from .readiness import build_long_context_prompt
from .telemetry import get_hardware_summary, sample_memory


def run_two_client_hol(
    base_url: str,
    *,
    model: str | None = None,
    long_context_tokens: int = 32768,
    stagger_s: float = 0.75,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Measure contended short-prompt TTFT while a long-context client is prefilling, plus 3-needle recall."""
    served = model or detect_model(base_url)
    mem_start = sample_memory()

    # Baseline uncontended short TTFT
    short_prompt = [{"role": "user", "content": "Give a concise 2-sentence explanation of Flash Attention."}]
    baseline = stream_chat_completion(base_url, served, short_prompt, max_tokens=160, temperature=0.3)

    long_prompt, needles = build_long_context_prompt(long_context_tokens)

    def _run_long() -> dict[str, Any]:
        return stream_chat_completion(
            base_url,
            served,
            [{"role": "user", "content": long_prompt}],
            max_tokens=512,
            temperature=0.3,
            timeout_s=600.0,
        )

    def _run_short() -> dict[str, Any]:
        time.sleep(stagger_s)
        t_start = time.monotonic()
        r = stream_chat_completion(base_url, served, short_prompt, max_tokens=160, temperature=0.3, timeout_s=300.0)
        r["finished_at_mono"] = time.monotonic()
        r["started_at_mono"] = t_start
        return r

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        f_long = pool.submit(_run_long)
        f_short = pool.submit(_run_short)
        res_long = f_long.result()
        res_short = f_short.result()

    needles_found = sum(1 for n in needles if n in res_long["content"])
    mem_end = sample_memory()
    report = {
        "suite": "macos-llm-bench 2-client-hol",
        "model": served,
        "long_context_tokens": long_context_tokens,
        "uncontended_short_ttft_s": baseline["ttft_s"],
        "contended_short_ttft_s": res_short["ttft_s"],
        "ttft_slowdown_x": round(res_short["ttft_s"] / max(baseline["ttft_s"], 0.01), 2),
        "long_ttft_s": res_long["ttft_s"],
        "long_prefill_tps": res_long["prefill_tps"],
        "long_decode_tps": res_long["decode_tps"],
        "long_needles_found": f"{needles_found}/{len(needles)}",
        "recall_intact": needles_found == len(needles),
        "swap_growth_mib": round(max(0.0, mem_end["swap_used_mib"] - mem_start["swap_used_mib"]), 2),
        "hardware": get_hardware_summary(),
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def run_parallel_shootout(
    base_url: str,
    *,
    model: str | None = None,
    concurrency: int = 4,
    max_tokens: int = 512,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Run N simultaneous clients with uniform client-side SSE timing and report aggregate tok/s."""
    served = model or detect_model(base_url)
    prompts = [
        "Implement a thread-safe bounded ring buffer in Python with docstrings.",
        "Explain how Apple Silicon Metal memory bandwidth limits autoregressive LLM decode.",
        "Write a clear SQL schema and query for double-entry accounting ledger reconciliation.",
        "Describe how speculative decoding (MTP and DFlash) accelerates transformer inference.",
    ]

    def _worker(i: int) -> dict[str, Any]:
        msg = [{"role": "user", "content": f"[Stream {i+1}] {prompts[i % len(prompts)]}"}]
        return stream_chat_completion(base_url, served, msg, max_tokens=max_tokens, temperature=0.3, timeout_s=300.0)

    t0 = time.monotonic()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        results = list(pool.map(_worker, range(concurrency)))
    wall_s = time.monotonic() - t0

    total_tokens = sum(int(r.get("completion_tokens") or 0) for r in results)
    per_stream_tps = [float(r["decode_tps"]) for r in results]
    ttfts = [float(r["ttft_s"]) for r in results]

    report = {
        "suite": "macos-llm-bench parallel-shootout",
        "model": served,
        "concurrency": concurrency,
        "wall_s": round(wall_s, 3),
        "total_completion_tokens": total_tokens,
        "aggregate_tok_s": round(total_tokens / max(wall_s, 0.01), 2),
        "median_stream_decode_tps": round(statistics.median(per_stream_tps), 2),
        "median_ttft_s": round(statistics.median(ttfts), 3),
        "hardware": get_hardware_summary(),
        "streams": results,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
