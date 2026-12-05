"""Unified CLI entrypoint for `macos-llm-bench`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .check_cmd import format_check_report, run_check
from .client import detect_model, normalize_base_url
from .concurrency import run_parallel_shootout, run_two_client_hol
from .cortheon_runner import run_cortheon
from .metal_probe import run_metal_probe
from .readiness import run_readiness
from .soak import run_soak


def _print_json(data: dict) -> None:
    print(json.dumps(data, indent=2))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="macos-llm-bench",
        description="Standalone Apple Silicon local LLM benchmark, readiness, intelligence, and stress-testing suite.",
    )
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    # 0. check (thin read-only server & Mac diagnostic)
    p_chk = sub.add_parser(
        "check",
        help="Read-only check of your running local server (Ollama/LM Studio/oMLX/llama.cpp): visible answers, tools, speed & swap-out",
    )
    p_chk.add_argument("--base-url", default=None, help="Server URL (auto-detects localhost Ollama/LM Studio/8080/8000 if omitted)")
    p_chk.add_argument("--model", default=None, help="Served model ID (auto-detected from /v1/models if omitted)")
    p_chk.add_argument("--context-tokens", type=int, default=8192, help="Target context size for recall/speed probe (default: 8192)")
    p_chk.add_argument("--passes", type=int, default=2, help="Number of same-pass timed context/speed runs (default: 2)")
    p_chk.add_argument("--min-decode-tps", type=float, default=15.0)
    p_chk.add_argument("--max-swap-mib", type=float, default=128.0)
    p_chk.add_argument("--detect-only", action="store_true", help="Inspect Mac hardware & running localhost ports only (zero inference)")
    p_chk.add_argument("--json", action="store_true", help="Output raw JSON receipt instead of plain-English summary")
    p_chk.add_argument("--out", type=Path, default=None, help="Optional path to save JSON receipt")

    # 1. metal
    p_metal = sub.add_parser("metal", help="Measure stabilized Metal GPU memory bandwidth (GB/s) & FP16 GEMM (TFLOP/s)")
    p_metal.add_argument("--repeats", type=int, default=7)
    p_metal.add_argument("--copies", type=int, default=32)
    p_metal.add_argument("--out", type=Path, default=None)

    # 2. readiness (6-gate)
    p_ready = sub.add_parser("readiness", help="Run standalone 6-gate macOS readiness check (load, chat, reasoning, tools, LC, speed)")
    p_ready.add_argument("--base-url", required=True, help="Local OpenAI-compatible server URL, e.g. http://127.0.0.1:8080/v1")
    p_ready.add_argument("--model", default=None, help="Served model ID (auto-detected from /v1/models if omitted)")
    p_ready.add_argument("--context-tokens", type=int, default=16384, help="Target long-context needle test size")
    p_ready.add_argument("--min-decode-tps", type=float, default=15.0)
    p_ready.add_argument("--no-require-reasoning", action="store_true", help="Allow models without separate reasoning_content")
    p_ready.add_argument("--out", type=Path, default=None)

    # 3. track-b-16gb (28 tasks)
    p_tb16 = sub.add_parser("track-b-16gb", help="Run our 28-task Track B 16 GB hard intelligence suite")
    p_tb16.add_argument("--self-test", action="store_true", help="Verify all 28 tasks & graders offline")
    p_tb16.add_argument("--base-url", help="Local server URL, e.g. http://127.0.0.1:8080/v1")
    p_tb16.add_argument("--model", default=None, help="Served model ID (auto-detected if omitted)")
    p_tb16.add_argument("--family", default="generic", help="Model family for recommended sampling (groot, lfm2.5, gemma-4, qwen3.5, ornith)")
    p_tb16.add_argument("--sampling", choices=("recommended", "greedy"), default="recommended")
    p_tb16.add_argument("--out", type=Path, default=None)

    # 4. track-b-frontier (24 tasks, AST grader)
    p_tbf = sub.add_parser("track-b-frontier", help="Run our 24-task Track B v2 Frontier intelligence suite (AST grader)")
    p_tbf.add_argument("--self-test", action="store_true", help="Verify all 24 tasks & AST grader offline")
    p_tbf.add_argument("--base-url", help="Local server URL, e.g. http://127.0.0.1:8080/v1")
    p_tbf.add_argument("--model", default=None, help="Served model ID (auto-detected if omitted)")
    p_tbf.add_argument("--family", default="generic", help="Model family for recommended sampling")
    p_tbf.add_argument("--sampling", choices=("recommended", "greedy"), default="recommended")
    p_tbf.add_argument("--seeds", default="42", help="Comma-separated seeds (e.g. 42 or 42,1337,2026)")
    p_tbf.add_argument("--axes", default="coding,math,tools,long_context")
    p_tbf.add_argument("--output-dir", type=Path, default=Path("results/track-b-frontier"))

    # 5. soak
    p_soak = sub.add_parser("soak", help="Run endurance soak with macOS swap-growth guard (or warm prefix-cache replay)")
    p_soak.add_argument("--base-url", required=True)
    p_soak.add_argument("--model", default=None)
    p_soak.add_argument("--minutes", type=float, default=10.0)
    p_soak.add_argument("--context-tokens", type=int, default=16384)
    p_soak.add_argument("--max-swap-mib", type=float, default=128.0)
    p_soak.add_argument("--prefix-cache-replay", action="store_true", help="Measure cold vs warm TTFT speedup across identical prefixes")
    p_soak.add_argument("--out", type=Path, default=None)

    # 6. concurrency
    p_conc = sub.add_parser("concurrency", help="Measure 2-client interactive head-of-line TTFT or N-client aggregate throughput")
    p_conc.add_argument("--base-url", required=True)
    p_conc.add_argument("--model", default=None)
    p_conc.add_argument("--mode", choices=("2client-hol", "parallel"), default="2client-hol")
    p_conc.add_argument("--context-tokens", type=int, default=32768, help="Long prompt size for 2client-hol")
    p_conc.add_argument("--clients", type=int, default=4, help="Number of simultaneous streams for parallel mode")
    p_conc.add_argument("--max-tokens", type=int, default=512)
    p_conc.add_argument("--out", type=Path, default=None)

    # 7. cortheon
    p_cort = sub.add_parser("cortheon", help="Run unmodified ashhart/Cortheon benchmarks (doctor, aime25, specverify, lcb32, bcb30)")
    p_cort.add_argument("--cortheon-dir", type=Path, required=True)
    p_cort.add_argument("--mode", choices=("doctor", "aime25", "specverify", "lcb32", "bcb30"), required=True)
    p_cort.add_argument("--base-url", default=None)
    p_cort.add_argument("--model", default=None)
    p_cort.add_argument("--drafter-url", default=None)
    p_cort.add_argument("--drafter-model", default=None)
    p_cort.add_argument("--out", type=Path, default=None)

    args = ap.parse_args(argv)

    if args.cmd == "check":
        res = run_check(
            args.base_url,
            model=args.model,
            context_tokens=args.context_tokens,
            passes=args.passes,
            min_decode_tps=args.min_decode_tps,
            max_swap_out_mib=args.max_swap_mib,
            detect_only=args.detect_only,
            out_path=args.out,
        )
        if args.json:
            _print_json(res)
        else:
            print(format_check_report(res))
        return 0 if res.get("status") in ("passed", "detected") else 1

    if args.cmd == "metal":
        _print_json(run_metal_probe(repeats=args.repeats, copy_iterations=args.copies, out_path=args.out))
        return 0

    if args.cmd == "readiness":
        res = run_readiness(
            args.base_url,
            model=args.model,
            context_tokens=args.context_tokens,
            min_decode_tps=args.min_decode_tps,
            require_reasoning=not args.no_require_reasoning,
            out_path=args.out,
        )
        _print_json(res)
        return 0 if res["all_passed"] else 1

    if args.cmd == "track-b-16gb":
        from . import track_b_16gb
        if args.self_test:
            return track_b_16gb.run_self_test()
        if not args.base_url:
            ap.error("--base-url is required unless --self-test is set")
        served = args.model or detect_model(args.base_url)
        res = track_b_16gb.evaluate_endpoint(
            args.base_url,
            served,
            family=args.family,
            sampling_mode=args.sampling,
            out_path=args.out,
        )
        _print_json(res)
        return 0

    if args.cmd == "track-b-frontier":
        from . import track_b_frontier
        if args.self_test:
            return track_b_frontier.run_self_test()
        if not args.base_url:
            ap.error("--base-url is required unless --self-test is set")
        root_url = normalize_base_url(args.base_url)
        served = args.model or detect_model(root_url)
        seeds = [int(s.strip()) for s in args.seeds.split(",") if s.strip()]
        axes = {a.strip() for a in args.axes.split(",") if a.strip()}
        res = track_b_frontier.evaluate_endpoint(
            root_url,
            served,
            label=served,
            family=args.family,
            output_dir=args.output_dir,
            sampling_mode=args.sampling,
            seeds=seeds,
            axes=axes,
        )
        _print_json(res)
        return 0

    if args.cmd == "soak":
        res = run_soak(
            args.base_url,
            model=args.model,
            minutes=args.minutes,
            context_tokens=args.context_tokens,
            max_swap_growth_mib=args.max_swap_mib,
            prefix_cache_replay=args.prefix_cache_replay,
            out_path=args.out,
        )
        _print_json(res)
        return 0 if res["passed"] else 1

    if args.cmd == "concurrency":
        if args.mode == "2client-hol":
            res = run_two_client_hol(
                args.base_url,
                model=args.model,
                long_context_tokens=args.context_tokens,
                out_path=args.out,
            )
            _print_json(res)
            return 0 if res["recall_intact"] else 1
        res = run_parallel_shootout(
            args.base_url,
            model=args.model,
            concurrency=args.clients,
            max_tokens=args.max_tokens,
            out_path=args.out,
        )
        _print_json(res)
        return 0

    if args.cmd == "cortheon":
        res = run_cortheon(
            args.cortheon_dir,
            args.mode,
            base_url=args.base_url,
            model=args.model,
            drafter_url=args.drafter_url,
            drafter_model=args.drafter_model,
            out_path=args.out,
        )
        _print_json(res)
        return 0 if res["passed"] else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
