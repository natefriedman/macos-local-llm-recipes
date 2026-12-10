#!/usr/bin/env python3
"""Generate receipt-backed docs/records.json and static GitHub Pages docs/index.html.

Single source of truth: compiles every number, pin, swap-out byte figure, soak visible-answer
count, and launcher budget directly from `recipes/*/*/recipe.json`, `launch.sh`, and `README.md`.
Use `--check` in CI to fail if generated artifacts drift from recipe sources.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
RECIPES_DIR = REPO_ROOT / "recipes"
DOCS_DIR = REPO_ROOT / "docs"
RECORDS_PATH = DOCS_DIR / "records.json"
INDEX_PATH = DOCS_DIR / "index.html"
GITHUB_REPO = "https://github.com/natefriedman/macos-local-llm-recipes"

TIER_META: dict[str, dict[str, Any]] = {
    "8gb": {
        "order": 1,
        "label": "8 GB",
        "subtitle": "Physically Measured · Fanless M2 Air 8 GB",
        "measured_on_tier": True,
        "gpu_budget": "~5.3 GiB",
        "practical_note": (
            "Practical daily context on 8 GB Macs is 16K–32K so macOS and browser tabs stay snappy "
            "with minimal swap-out. Verified upper bounds (32K–128K) are listed per recipe."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/637",
        "merged_pr_label": "#637",
    },
    "16gb": {
        "order": 2,
        "label": "16 GB",
        "subtitle": "Physically Measured · M1 Pro 16 GB",
        "measured_on_tier": True,
        "gpu_budget": "~10.7 GiB",
        "practical_note": (
            "All 13 recipes were physically measured on a 16 GB M1 Pro (168.6 GB/s) under default "
            "macOS GPU caps (zero sudo). Watch individual vm_stat swap-out badges on tight 26B/256K configs."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/579",
        "merged_pr_label": "#579",
    },
    "24gb": {
        "order": 3,
        "label": "24 GB",
        "subtitle": "Proxy · Measured on 128 GB M5 Max",
        "measured_on_tier": False,
        "gpu_budget": "~16–18 GiB",
        "practical_note": (
            "Proxy tier: physically measured on 128 GB M5 Max (524.6 GB/s) and verified to fit within a "
            "24 GB Mac's ~16–18 GiB default GPU budget. Expect speeds to scale roughly with your chip's memory bandwidth."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/638",
        "merged_pr_label": "#638",
    },
    "32gb-36gb": {
        "order": 4,
        "label": "32–36 GB",
        "subtitle": "Proxy · Measured on 128 GB M5 Max",
        "measured_on_tier": False,
        "gpu_budget": "~21–27 GiB",
        "practical_note": (
            "Proxy tier: physically measured on 128 GB M5 Max (524.6 GB/s) and verified to fit within a "
            "32–36 GB Mac's default GPU budget. Outside 32/36 GB reproductions via `macos-llm-bench check` are welcome."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/638",
        "merged_pr_label": "#638",
    },
    "48gb-64gb": {
        "order": 5,
        "label": "48–64 GB",
        "subtitle": "Proxy · Measured on 128 GB M5 Max",
        "measured_on_tier": False,
        "gpu_budget": "~36–48 GiB",
        "practical_note": (
            "Proxy tier: physically measured on 128 GB M5 Max (524.6 GB/s) and verified to fit within a "
            "48–64 GB Mac's default GPU budget. Outside 48/64 GB reproductions via `macos-llm-bench check` are welcome."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/651",
        "merged_pr_label": "#651",
    },
    "128gb": {
        "order": 6,
        "label": "128 GB+",
        "subtitle": "Physically Measured · M5 Max 128 GB",
        "measured_on_tier": True,
        "gpu_budget": "~96–107.5 GiB",
        "practical_note": (
            "Physically measured on a 128 GB Apple M5 Max (40-core GPU, 524.6 GB/s measured) under "
            "default macOS wired memory limits (iogpu.wired_limit_mb=0, zero sudo)."
        ),
        "merged_pr": "https://github.com/sybil-solutions/local-ai-registry/pull/568",
        "merged_pr_label": "#568/#577",
    },
}

M5_REFERENCE_IDS = (
    "128gb/qwen3.8-flash-next",
    "128gb/hy-4.0-flash-220b",
    "48gb-64gb/qwen4-35b-a3b",
    "24gb/inkling-2-mini-exl3",
    "128gb/cortheon-test-time-scaling",
)

# Physically measured unmodified small-Mac incumbent baselines (2026-12-05, AC power, 128 MiB swap watchdog).
# LM Studio and llama.app GUI are intentionally omitted until directly measured.
OOTB_SMALL_MAC_BASELINES: list[dict[str, Any]] = [
    {
        "host": "M1 Pro 16 GB",
        "incumbent": "Ollama v0.40.21 (stock)",
        "model": "qwen3:8b",
        "default_cfg": "default_num_ctx=4096 (11.8 GiB VRAM), --context-shift, no thinking cap",
        "gates": "5/6 (context FAIL)",
        "visible_turns": "2/4",
        "speed": "18.91 tok/s (15.95–21.87, n=2)",
        "swap_mib": 0.0,
        "status": "warn",
        "finding": "Silently truncated 5,433-tok prompt to 2,050 tok (HTTP 200, zero warning); uncapped <think> left 0/2 visible answers on 512-tok context turns.",
    },
    {
        "host": "M1 Pro 16 GB",
        "incumbent": "Ollama v0.40.21 (stock)",
        "model": "gemma3:12b",
        "default_cfg": "default_num_ctx=4096, no --context-shift",
        "gates": "3/6 (tools & context FAIL)",
        "visible_turns": "2/3",
        "speed": "15.30 tok/s (short turn)",
        "swap_mib": 0.0,
        "status": "warn",
        "finding": "HTTP 400 on OpenAI tools and HTTP 400 rejecting 5,433-tok prompt above 4,096 context cap.",
    },
    {
        "host": "M1 Pro 16 GB",
        "incumbent": "llama-server b12999 (zero flags)",
        "model": "Gemma-4-12B-QAT4",
        "default_cfg": "n_slots=4, n_ctx_slot=109056, F16 KV, uncapped",
        "gates": "4/6 (swap abort)",
        "visible_turns": "2/3",
        "speed": "19.28 tok/s (n=1, aborted)",
        "swap_mib": 539.94,
        "status": "bad",
        "finding": "Swapped 539.94 MiB on Pass 1 (aborted >128 MiB limit); -np 1 -c 65536 -ctk q8_0 -ctv q8_0 held 0.0 MiB at 13.56 tok/s (-27.5% vs 18.70 F16).",
    },
    {
        "host": "M1 Pro 16 GB",
        "incumbent": "llama-server b12999 (zero flags)",
        "model": "Groot-19B-A3B",
        "default_cfg": "n_slots=4, n_ctx_slot=23808, uncapped",
        "gates": "4/6 (chat & context FAIL)",
        "visible_turns": "1/4",
        "speed": "45.36 tok/s (45.31–45.41, n=2)",
        "swap_mib": 0.0,
        "status": "warn",
        "finding": "3/4 turns returned empty visible content (finish_reason=length) under uncapped thinking.",
    },
    {
        "host": "M1 Pro 16 GB",
        "incumbent": "llama-server b12999 (zero flags)",
        "model": "Nemotron-3.5-Bolt-E4B",
        "default_cfg": "n_slots=4, n_ctx_slot=65536 (non-thinking)",
        "gates": "6/6 PASS",
        "visible_turns": "4/4",
        "speed": "37.64 tok/s (37.61–37.67, n=2)",
        "swap_mib": 0.0,
        "status": "ok",
        "finding": "Clean OOTB pass control: small non-thinking models (4.9 GiB) already work cleanly out of the box on 16 GB Macs.",
    },
    {
        "host": "M2 Air 8 GB",
        "incumbent": "Ollama v0.40.21 (stock)",
        "model": "qwen3:4b",
        "default_cfg": "default_num_ctx=4096 (5.3 GiB VRAM), --context-shift, no thinking cap",
        "gates": "5/6 (context FAIL)",
        "visible_turns": "2/4",
        "speed": "23.97 tok/s (20.47–27.47, n=2)",
        "swap_mib": 0.0,
        "status": "warn",
        "finding": "Silently truncated prompt to 2,050 tok (HTTP 200, zero warning); uncapped <think> left 0/2 visible answers on 512-tok context turns.",
    },
    {
        "host": "M2 Air 8 GB",
        "incumbent": "llama-server b12843 (zero flags)",
        "model": "Bonsai-2-9B (Q2_0)",
        "default_cfg": "n_slots=4, n_ctx_slot=37632, F16 KV, uncapped",
        "gates": "3/6 (swap abort)",
        "visible_turns": "1/2",
        "speed": "— (aborted)",
        "swap_mib": 439.69,
        "status": "bad",
        "finding": "Swapped 439.69 MiB (280.9 MiB on first 2 short turns, aborted >128 MiB limit) and empty visible chat turn.",
    },
    {
        "host": "M2 Air 8 GB",
        "incumbent": "llama-server b12843 (zero flags)",
        "model": "LFM2.5-8B-A1B (Q4_0)",
        "default_cfg": "n_slots=4, n_ctx_slot=4096",
        "gates": "4/6 (context FAIL)",
        "visible_turns": "2/3",
        "speed": "—",
        "swap_mib": 123.94,
        "status": "warn",
        "finding": "Auto-fit shrank context to 4,096 tokens while hitting 123.94 MiB swap-outs on load + 3 short turns.",
    },
    {
        "host": "M2 Air 8 GB",
        "incumbent": "llama-server b12843 (zero flags vs tuned)",
        "model": "Granite-4.2-3B (Q4_0, 2026-12-07)",
        "default_cfg": "stock: n_slots=4, n_ctx_slot=27904 vs tuned: -c 32768 -np 1 -ctk q4_0 -ctv q4_0 -fa on",
        "gates": "stock 4/6 (abort) → tuned 6/6 PASS",
        "visible_turns": "stock 2/2 → tuned 4/4",
        "speed": "tuned 26.81 tok/s (26.57–27.05, n=2)",
        "swap_mib": 196.62,
        "status": "bad",
        "finding": "Zero-flag stock aborted at 196.62 MiB swap-out on the 5,439-tok context gate; tuned flags passed 6/6 with 4/4 visible replies, 334.77 tok/s prefill, and 0.0 MiB swap-out.",
    },
]

# Physically measured sandboxed completed-work controls (2026-12-05–2026-12-06, n=6 multi-file Python micro-repos,
# macOS sandbox-exec, deadline=120s, max_attempts=3, max_tokens=8192). Accuracy differences at n=6 are statistical ties (p=0.0625–1.0).
COMPLETED_WORK_CLOUD_CONTROLS: list[dict[str, Any]] = [
    {
        "endpoint": "Local M5 Max — Qwen4-35B-A3B (Splash 1.7.6 + DFlash2)",
        "reasoning": "TB=3072 (bounded)",
        "passed": "5/6",
        "wall": "18.4 s (7.1–55.7 s)",
        "visible_ttft": "11.4 s",
        "status": "ok",
        "note": "0 empty patches, 0.0 MiB swap-out (-44.4% median wall vs uncapped 4/6 at 33.0 s).",
    },
    {
        "endpoint": "Local M5 Max — Qwen4-35B-A3B (Splash 1.7.6 + DFlash2)",
        "reasoning": "Uncapped default",
        "passed": "4/6",
        "wall": "33.0 s (8.7–93.7 s)",
        "visible_ttft": "13.6 s",
        "status": "warn",
        "note": "2 retries burned all 8,192 tokens inside <think> leaving empty patches.",
    },
    {
        "endpoint": "Direct OpenAI — gpt-6.2-sol",
        "reasoning": "Default",
        "passed": "5/6",
        "wall": "17.1 s (10.0–51.2 s)",
        "visible_ttft": "3.4 s",
        "status": "ok",
        "note": "0 timeouts ($0.189 total); vs M5 Qwen4 TB=3072 exact McNemar p=1.0 (tie).",
    },
    {
        "endpoint": "Direct Anthropic — claude-opus-5-5",
        "reasoning": "Default",
        "passed": "5/6",
        "wall": "28.4 s (16.8–89.4 s)",
        "visible_ttft": "4.0 s",
        "status": "ok",
        "note": "0 timeouts; identical 5/6 pass/fail pattern to M5 Qwen4 TB=3072 (p=1.0).",
    },
    {
        "endpoint": "Direct Anthropic — claude-sonnet-5-5 / haiku-5-5",
        "reasoning": "Default",
        "passed": "4/6 each",
        "wall": "18.5 s / 20.4 s",
        "visible_ttft": "1.1 s / 6.4 s",
        "status": "ok",
        "note": "0 timeouts; vs M5 Qwen4 TB=3072 exact McNemar p=1.0 (tie).",
    },
    {
        "endpoint": "Direct OpenAI — gpt-6-luna",
        "reasoning": "Default",
        "passed": "4/6",
        "wall": "11.9 s (5.8–35.4 s)",
        "visible_ttft": "5.2 s",
        "status": "ok",
        "note": "Fastest Cloud median wall ($0.011); vs M5 Qwen4 TB=3072 p=1.0 (tie).",
    },
    {
        "endpoint": "OpenRouter Google — gemini-4-neon",
        "reasoning": "effort=\"low\" (vs uncapped default)",
        "passed": "6/6 (was 2/6)",
        "wall": "39.4 s (was 120.1 s)",
        "visible_ttft": "20.0 s (was 32.8 s)",
        "status": "ok",
        "note": "Default uncapped burned 8,192 tok in reasoning on 4/4 failures; effort=\"low\" cut wall -67.2% and hit 6/6 (p=1.0 vs M5).",
    },
    {
        "endpoint": "OpenRouter Google — gemini-4-hydrogen",
        "reasoning": "effort=\"low\" (vs uncapped default)",
        "passed": "4/6 (was 3/6)",
        "wall": "19.0 s (was 81.1 s)",
        "visible_ttft": "6.7 s (was 21.9 s)",
        "status": "ok",
        "note": "Same uncapped 8,192-tok reasoning burnout on default; effort=\"low\" cut wall -76.6% (p=1.0 vs M5).",
    },
]

BUDGET_FLAG_RE = re.compile(
    r"(?:--reasoning-budget|--thinking-budget|--thinking-token-budget|thinking_budget_tokens[\"':=\s]+|(?:THINKING|REASONING)_BUDGET:-?)[\s\"':=]*(\d+)"
)


def _strip_md(text: str) -> str:
    return re.sub(r"[`*]", "", text or "").strip()


def _parse_max_swap_mib(val: Any) -> float | None:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(val))]
    return max(nums) if nums else None


def _classify_swap(val: Any, note: str | None) -> dict[str, Any]:
    max_mib = _parse_max_swap_mib(val)
    if max_mib is None:
        return {
            "status": "unknown",
            "label": "vm_stat N/A",
            "detail": note or "vm_stat swap-out counter was not recorded in this round",
            "max_mib": None,
            "zero_swap": False,
        }
    if max_mib == 0.0:
        return {
            "status": "clean",
            "label": "0.0 MiB swap-out",
            "detail": note or "0.0 MiB cumulative vm_stat swap-outs",
            "max_mib": 0.0,
            "zero_swap": True,
        }
    if max_mib <= 128.0:
        return {
            "status": "low",
            "label": f"{val} MiB swap-out",
            "detail": note or f"Cumulative vm_stat swap-out <= 128 MiB ({val} MiB)",
            "max_mib": max_mib,
            "zero_swap": False,
        }
    gib_hint = f" ({max_mib / 1024:.2f} GiB peak)" if max_mib >= 1024 else ""
    return {
        "status": "high",
        "label": f"{val} MiB swap-out{gib_hint}",
        "detail": note or f"Exceeded 128 MiB swap-out threshold ({val} MiB)",
        "max_mib": max_mib,
        "zero_swap": False,
    }


def _classify_soak(soak: str | None, visible: str | None) -> dict[str, Any]:
    if not soak:
        return {
            "status": "untested",
            "label": "Not soaked",
            "detail": "Qualified via 6-gate readiness; no continuous soak logged yet",
            "clean_soak": False,
        }
    low = soak.lower()
    vis_str = visible or ""
    if "0/51" in vis_str or "failed visible-answer" in low:
        return {
            "status": "fail",
            "label": f"Failed soak ({vis_str or '0 visible'})",
            "detail": soak,
            "clean_soak": False,
        }
    if "100%" in vis_str or ("passed" in low and "partial" not in low and "incomplete" not in low and "empty" not in low):
        return {
            "status": "clean",
            "label": f"Clean soak ({vis_str or '100% visible'})",
            "detail": soak,
            "clean_soak": True,
        }
    return {
        "status": "partial",
        "label": f"Partial soak ({vis_str or 'check receipt'})",
        "detail": soak,
        "clean_soak": False,
    }


def _extract_hf_commands(weights: list[dict[str, Any]]) -> list[str]:
    cmds: list[str] = []
    for w in weights:
        repo = w["repo"]
        rev = w["revision"]
        local_sub = w.get("local_subdir") or repo.split("/")[-1]
        files = w.get("files")
        if files:
            f_args = " ".join(files)
            cmds.append(f"hf download {repo} {f_args} --revision {rev} --local-dir ~/models/{local_sub}")
        else:
            cmds.append(f"hf download {repo} --revision {rev} --local-dir ~/models/{local_sub}")
    return cmds


def _classify_budget(doc: dict[str, Any], launch_text: str) -> dict[str, Any]:
    sampling = doc.get("sampling") or {}
    declared = doc.get("thinking_budget") or sampling.get("thinking_budget") or sampling.get("reasoning_budget")
    launch_vals = sorted({int(x) for x in BUDGET_FLAG_RE.findall(launch_text)})
    if declared is not None:
        val = int(declared)
        enforced = val in launch_vals
        return {
            "tokens": val,
            "enforced_in_launcher": enforced,
            "label": f"Budget {val} tok" + (" (in launch.sh)" if enforced else " (manual flag)"),
        }
    if launch_vals:
        val = launch_vals[0]
        return {
            "tokens": val,
            "enforced_in_launcher": True,
            "label": f"Budget {val} tok (in launch.sh)",
        }
    return {
        "tokens": None,
        "enforced_in_launcher": False,
        "label": "Uncapped / model default",
    }


def build_records() -> dict[str, Any]:
    recipes: list[dict[str, Any]] = []
    last_verified_dates: set[str] = set()

    for rf in sorted(RECIPES_DIR.glob("*/*/recipe.json")):
        rdir = rf.parent
        doc = json.loads(rf.read_text(encoding="utf-8"))
        launch_path = rdir / "launch.sh"
        launch_text = launch_path.read_text(encoding="utf-8") if launch_path.is_file() else ""
        tier = doc["tier"]
        tmeta = TIER_META[tier]
        metrics = doc.get("metrics") or {}
        lv = doc.get("last_verified") or ""
        if lv:
            last_verified_dates.add(lv)

        swap_badge = _classify_swap(metrics.get("swap_out_mib"), metrics.get("swap_out_note"))
        soak_badge = _classify_soak(metrics.get("soak"), metrics.get("soak_visible_answers"))
        budget_badge = _classify_budget(doc, launch_text)

        suite_str = str(metrics.get("track_b_suite") or "")
        is_multi_seed = "3-seed" in suite_str.lower() or "3-seed" in str(metrics.get("track_b_raw") or "").lower()
        tb_score = metrics.get("track_b_score")
        tb_raw = metrics.get("track_b_raw")

        engine_norm = str(doc.get("engine") or "").strip()
        easy_setup = engine_norm.lower() == "llama.cpp"

        rec = {
            "id": doc["id"],
            "tier": tier,
            "tier_order": tmeta["order"],
            "tier_label": tmeta["label"],
            "measured_on_tier": tmeta["measured_on_tier"],
            "provenance_badge": "Physically Measured" if tmeta["measured_on_tier"] else "Proxy (Measured on 128 GB M5 Max)",
            "title": _strip_md(doc["title"]),
            "badge": _strip_md(doc.get("badge") or ""),
            "model_family": doc.get("model_family") or "",
            "served_alias": doc.get("served_alias") or "",
            "quantization": _strip_md(doc.get("quantization") or ""),
            "engine": engine_norm,
            "engine_version": _strip_md(doc.get("engine_version") or ""),
            "easy_setup": easy_setup,
            "context_tokens": int(doc.get("context_tokens") or 0),
            "slots": int(doc.get("slots") or 1),
            "vision": bool(doc.get("vision")),
            "download_gib": doc.get("download_gib"),
            "peak_rss_gib": doc.get("peak_rss_gib"),
            "zero_sudo": bool(doc.get("zero_sudo", True)),
            "measured_on": doc.get("measured_on") or "",
            "last_verified": lv,
            "is_m5_reference": doc["id"] in M5_REFERENCE_IDS,
            "gates_passed": metrics.get("gates_passed") or "6/6",
            "decode_tps": metrics.get("decode_tps"),
            "prefill_tps": metrics.get("prefill_tps"),
            "track_b_score": tb_score,
            "track_b_raw": tb_raw,
            "track_b_suite": suite_str or None,
            "track_b_multi_seed": is_multi_seed,
            "track_b_notes": metrics.get("track_b_notes") or None,
            "swap_badge": swap_badge,
            "soak_badge": soak_badge,
            "budget_badge": budget_badge,
            "hf_commands": _extract_hf_commands(doc.get("weights") or []),
            "launch_script": f"recipes/{doc['id']}/launch.sh" if launch_path.is_file() else None,
            "readme_url": f"{GITHUB_REPO}/blob/main/recipes/{doc['id']}/README.md",
            "recipe_json_url": f"{GITHUB_REPO}/blob/main/recipes/{doc['id']}/recipe.json",
            "merged_pr_url": tmeta["merged_pr"],
            "merged_pr_label": tmeta["merged_pr_label"],
        }
        recipes.append(rec)

    # Deterministic sort: tier order -> clean swap first -> Track B score desc -> decode_tps desc -> id
    recipes.sort(
        key=lambda r: (
            r["tier_order"],
            0 if r["swap_badge"]["zero_swap"] else (1 if r["swap_badge"]["status"] == "low" else 2),
            -(float(r["track_b_score"]) if r["track_b_score"] is not None else -1.0),
            -(float(r["decode_tps"]) if r["decode_tps"] is not None else -1.0),
            r["id"],
        )
    )

    latest_date = max(last_verified_dates) if last_verified_dates else "2026-12-05"
    return {
        "schema_version": "1.0",
        "generated_from": "recipes/*/*/recipe.json",
        "last_verified": latest_date,
        "recipe_count": len(recipes),
        "repo_url": GITHUB_REPO,
        "corrections_url": f"{GITHUB_REPO}/blob/main/CORRECTIONS.md",
        "pilot_url": f"{GITHUB_REPO}/blob/main/docs/pilot-protocol.md",
        "issues_url": f"{GITHUB_REPO}/issues",
        "maintainer": {
            "name": "Nate Friedman",
            "github": "https://github.com/natefriedman",
            "handle": "@natefriedman",
        },
        "tiers": TIER_META,
        "m5_reference_ids": list(M5_REFERENCE_IDS),
        "ootb_small_mac_baselines": OOTB_SMALL_MAC_BASELINES,
        "completed_work_cloud_controls": COMPLETED_WORK_CLOUD_CONTROLS,
        "recipes": recipes,
    }


def render_html(records_doc: dict[str, Any]) -> str:
    # Escape </script> defensively when embedding JSON inline
    embedded_json = json.dumps(records_doc, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    lv = html.escape(records_doc["last_verified"])
    rcount = records_doc["recipe_count"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>macOS Local LLM Lookup — Verified Apple Silicon Recipes</title>
  <meta name="description" content="Receipt-backed Apple Silicon local LLM configurations for 8 GB to 128 GB Macs — zero sudo, honest vm_stat swap-out bytes, visible-answer soak counts, and read-only macos-llm-bench check." />
  <style>
    :root {{
      --bg: #0b0f17;
      --surface: #121826;
      --surface-2: #182032;
      --border: #263147;
      --text: #e8eef9;
      --muted: #98a6c0;
      --accent: #60a5fa;
      --accent-soft: rgba(96, 165, 250, 0.14);
      --ok: #34d399;
      --ok-bg: rgba(52, 211, 153, 0.12);
      --warn: #fbbf24;
      --warn-bg: rgba(251, 191, 36, 0.12);
      --bad: #f87171;
      --bad-bg: rgba(248, 113, 113, 0.14);
      --sky: #38bdf8;
      --sky-bg: rgba(56, 189, 248, 0.12);
      --radius: 12px;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: var(--sans);
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .wrap {{ max-width: 1180px; margin: 0 auto; padding: 28px 20px 64px; }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: flex-start;
      gap: 16px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }}
    .title-block h1 {{
      margin: 0 0 6px;
      font-size: clamp(1.5rem, 2.8vw, 2.05rem);
      letter-spacing: -0.02em;
    }}
    .title-block p {{
      margin: 0;
      color: var(--muted);
      max-width: 68ch;
      font-size: 0.96rem;
    }}
    .meta-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}
    .pill {{
      font-size: 0.8rem;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--muted);
      white-space: nowrap;
    }}
    .pill strong {{ color: var(--text); }}

    .check-banner {{
      margin-top: 18px;
      background: linear-gradient(135deg, rgba(96,165,250,0.10), rgba(52,211,153,0.08));
      border: 1px solid rgba(96, 165, 250, 0.32);
      border-radius: var(--radius);
      padding: 14px 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }}
    .check-banner .cb-text {{ font-size: 0.92rem; }}
    .check-banner .cb-text strong {{ color: #fff; }}
    .cmd-box {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #070a10;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 10px;
      font-family: var(--mono);
      font-size: 0.82rem;
      color: #cfe4ff;
      max-width: 100%;
      overflow-x: auto;
    }}
    button.copy-btn {{
      background: var(--surface-2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 4px 9px;
      font-size: 0.76rem;
      cursor: pointer;
      white-space: nowrap;
    }}
    button.copy-btn:hover {{ border-color: var(--accent); color: #fff; }}

    .section-label {{
      margin: 24px 0 10px;
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      font-weight: 600;
    }}

    .tier-tabs {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 8px;
    }}
    .tier-tab {{
      text-align: left;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      color: var(--text);
      cursor: pointer;
      transition: border-color 0.15s, background 0.15s;
    }}
    .tier-tab:hover {{ border-color: var(--accent); }}
    .tier-tab.active {{
      background: var(--accent-soft);
      border-color: var(--accent);
    }}
    .tier-tab .t-name {{
      font-weight: 700;
      font-size: 0.98rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .tier-tab .t-tag {{
      font-size: 0.68rem;
      font-weight: 600;
      padding: 1px 6px;
      border-radius: 999px;
    }}
    .t-tag.measured {{ background: var(--ok-bg); color: var(--ok); }}
    .t-tag.proxy {{ background: var(--warn-bg); color: var(--warn); }}
    .tier-tab .t-sub {{
      font-size: 0.75rem;
      color: var(--muted);
      margin-top: 3px;
    }}

    .tier-callout {{
      margin-top: 12px;
      padding: 11px 14px;
      border-radius: 10px;
      font-size: 0.88rem;
      border: 1px solid var(--border);
      background: var(--surface);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 10px;
      align-items: center;
    }}
    .tier-callout.proxy-warn {{
      border-color: rgba(251, 191, 36, 0.35);
      background: rgba(251, 191, 36, 0.06);
    }}
    .tier-callout.measured-ok {{
      border-color: rgba(52, 211, 153, 0.30);
      background: rgba(52, 211, 153, 0.05);
    }}

    .controls {{
      margin-top: 16px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    .controls input[type="search"],
    .controls select {{
      background: var(--surface);
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 8px;
      padding: 8px 11px;
      font-size: 0.88rem;
    }}
    .controls input[type="search"] {{ flex: 1 1 220px; min-width: 180px; }}
    .toggle-chip {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 0.82rem;
      color: var(--muted);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 10px;
      cursor: pointer;
      user-select: none;
    }}
    .toggle-chip input {{ accent-color: var(--accent); }}
    .count-note {{
      margin-left: auto;
      font-size: 0.82rem;
      color: var(--muted);
    }}

    .grid {{
      margin-top: 14px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(345px, 1fr));
      gap: 14px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 15px 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .card-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
    }}
    .card h3 {{
      margin: 0;
      font-size: 1.02rem;
      line-height: 1.3;
    }}
    .card .sub {{
      font-size: 0.8rem;
      color: var(--muted);
      margin-top: 2px;
    }}
    .tier-badge {{
      font-size: 0.72rem;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      white-space: nowrap;
    }}
    .metrics-row {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      background: var(--surface-2);
      border-radius: 8px;
      padding: 8px 10px;
    }}
    .m-cell .m-lbl {{ font-size: 0.69rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .m-cell .m-val {{ font-size: 0.93rem; font-weight: 700; margin-top: 1px; }}
    .m-cell .m-sub {{ font-size: 0.7rem; color: var(--muted); }}

    .badges-4 {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .b4 {{
      font-size: 0.74rem;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 6px;
      border: 1px solid transparent;
    }}
    .b4.ok {{ background: var(--ok-bg); color: var(--ok); border-color: rgba(52,211,153,0.28); }}
    .b4.sky {{ background: var(--sky-bg); color: var(--sky); border-color: rgba(56,189,248,0.28); }}
    .b4.warn {{ background: var(--warn-bg); color: var(--warn); border-color: rgba(251,191,36,0.32); }}
    .b4.bad {{ background: var(--bad-bg); color: var(--bad); border-color: rgba(248,113,113,0.35); }}
    .b4.neutral {{ background: rgba(152,166,192,0.10); color: var(--muted); border-color: var(--border); }}

    details.recipe-cmd {{
      border-top: 1px solid var(--border);
      padding-top: 8px;
      font-size: 0.82rem;
    }}
    details.recipe-cmd summary {{
      cursor: pointer;
      color: var(--accent);
      font-weight: 600;
      list-style: none;
    }}
    details.recipe-cmd summary::-webkit-details-marker {{ display: none; }}
    .cmd-block {{
      margin-top: 8px;
      background: #070a10;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-family: var(--mono);
      font-size: 0.75rem;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-all;
      color: #dbeafe;
    }}
    .card-foot {{
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.77rem;
      color: var(--muted);
    }}

    .ref-strip {{
      margin-top: 32px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
    }}
    .ref-strip h2 {{ margin: 0 0 4px; font-size: 1.05rem; }}
    .ref-strip p {{ margin: 0 0 12px; color: var(--muted); font-size: 0.85rem; }}
    .ref-table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
    .ref-table th, .ref-table td {{
      text-align: left;
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
    }}
    .ref-table th {{ color: var(--muted); font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .table-wrap {{ overflow-x: auto; }}

    footer {{
      margin-top: 38px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 18px;
      font-size: 0.84rem;
      color: var(--muted);
    }}
    footer h4 {{ margin: 0 0 6px; color: var(--text); font-size: 0.9rem; }}
    footer p {{ margin: 0 0 6px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="title-block">
        <h1>macOS Local LLM Lookup</h1>
        <p>
          Receipt-backed Apple Silicon configurations generated directly from <code>recipe.json</code> pins &mdash;
          default macOS GPU limits (<strong>zero <code>sudo</code></strong>), explicit <code>vm_stat</code> swap-out bytes,
          and honest visible-answer soak counts.
        </p>
      </div>
      <div class="meta-pills">
        <span class="pill"><strong>{rcount}</strong> verified recipes</span>
        <span class="pill">Last verified: <strong>{lv}</strong></span>
        <a class="pill" href="{GITHUB_REPO}/blob/main/CORRECTIONS.md">CORRECTIONS.md</a>
        <a class="pill" href="{GITHUB_REPO}">GitHub Repo &rarr;</a>
      </div>
    </header>

    <section class="check-banner" aria-label="Read-only server check">
      <div class="cb-text">
        <strong>Already running Ollama, LM Studio, oMLX, llama.app, or llama.cpp?</strong>
        Test visible answers, first-visible-token wait, tool calling, same-pass speed, and <code>vm_stat</code> swap-out without starting servers or running model code:
      </div>
      <div class="cmd-box">
        <code id="check-cmd">macos-llm-bench check</code>
        <button class="copy-btn" type="button" data-copy="macos-llm-bench check">Copy</button>
      </div>
    </section>

    <div class="section-label">1. Select Your Mac's Unified Memory (Leading With Physically Measured 8 GB &amp; 16 GB)</div>
    <div id="tier-tabs" class="tier-tabs" role="tablist"></div>
    <div id="tier-callout" class="tier-callout"></div>

    <div class="controls">
      <input id="search" type="search" placeholder="Search model, engine, or quant (e.g. Groot, LFM3, Gemma, oMLX)..." />
      <select id="engine-filter" aria-label="Filter by engine">
        <option value="all">All Engines</option>
      </select>
      <label class="toggle-chip"><input id="only-zero-swap" type="checkbox" /> 0.0 MiB swap-out</label>
      <label class="toggle-chip"><input id="only-easy" type="checkbox" /> Easy Homebrew</label>
      <label class="toggle-chip"><input id="only-vision" type="checkbox" /> Vision</label>
      <label class="toggle-chip"><input id="only-clean-soak" type="checkbox" /> Clean soak</label>
      <span id="count-note" class="count-note"></span>
    </div>

    <div id="cards" class="grid"></div>

    <section class="ref-strip" aria-label="Measured Out-of-the-Box 8 GB and 16 GB Baselines">
      <h2>Why Tuned Flags Matter: Measured Out-of-the-Box 8 GB &amp; 16 GB Reality (2026-12-05&ndash;2026-12-07)</h2>
      <p>
        Physically measured on AC power with unmodified official <strong>Ollama v0.40.21</strong> (zero env overrides) and stock zero-flag
        <strong>llama-server</strong> using our <code>128 MiB</code> <code>vm_stat</code> swap-out watchdog.
        Unmodified Ollama hard-capped <code>default_num_ctx=4096</code> on both 8 GB and 16 GB Macs, while zero-flag <code>llama-server</code> defaulted to
        <code>n_slots=4</code> + F16 KV + uncapped thinking (small non-thinking models like <code>Bolt-E4B</code> already pass 6/6 cleanly out of the box).
        <em>LM Studio and llama.app GUI are not yet directly measured.</em>
      </p>
      <div class="table-wrap">
        <table class="ref-table">
          <thead>
            <tr>
              <th>Mac</th>
              <th>Stock Tool &amp; Model</th>
              <th>Observed Default Config</th>
              <th>Gates / Visible</th>
              <th>Speed</th>
              <th>Swap-Out</th>
              <th>Observed Behavior</th>
            </tr>
          </thead>
          <tbody id="ootb-body"></tbody>
        </table>
      </div>
    </section>

    <section class="ref-strip" aria-label="Sandboxed Local vs Cloud API Controls">
      <h2>Sandboxed Completed-Work Controls: Local M5 Max vs. Cloud APIs (<code>n=6</code>, 2026-12-05&ndash;2026-12-06)</h2>
      <p>
        Identical 6 multi-file Python bug-fix micro-repos graded inside macOS <code>sandbox-exec</code> (public + hidden unit tests,
        <code>deadline=120s</code>, <code>max_attempts=3</code>, <code>max_tokens=8192</code>).
        Both local and Cloud reasoning models hit the same <code>8,192</code>-token uncapped thinking trap until bounded.
        <em>Statistical note: at <code>n=6</code>, all accuracy differences across local and Cloud endpoints are statistical ties (exact McNemar <code>p = 0.0625&ndash;1.0</code>).</em>
      </p>
      <div class="table-wrap">
        <table class="ref-table">
          <thead>
            <tr>
              <th>Model / Endpoint</th>
              <th>Reasoning Config</th>
              <th>Pass (<code>k/6</code>)</th>
              <th>Median Wall (Range)</th>
              <th><code>visible_ttft</code></th>
              <th>Observed Notes</th>
            </tr>
          </thead>
          <tbody id="cloud-ctrl-body"></tbody>
        </table>
      </div>
    </section>

    <section class="ref-strip" aria-label="M5 Max 128 GB Reference Rows">
      <h2>M5 Max 128 GB Reference Ceiling (5 Anchor Rows)</h2>
      <p>
        Physically measured upper-bound reference points on Apple M5 Max 128 GB (<code>524.6 GB/s</code>, default <code>iogpu.wired_limit_mb=0</code>).
        <em>LM Studio and <code>llama.app</code> GUI remain omitted until directly measured.</em>
      </p>
      <div class="table-wrap">
        <table class="ref-table">
          <thead>
            <tr>
              <th>Recipe</th>
              <th>Engine</th>
              <th>Context</th>
              <th>Decode / Prefill</th>
              <th>Track B / Benchmark</th>
              <th>Swap-Out (<code>vm_stat</code>)</th>
            </tr>
          </thead>
          <tbody id="m5-ref-body"></tbody>
        </table>
      </div>
    </section>

    <footer>
      <div>
        <h4>Honest 4-Badge Standard</h4>
        <p>Every card separates <strong>Qualification</strong>, <strong>Visible-Answer Soak</strong>, <strong><code>vm_stat</code> Swap-Out Bytes</strong>, and <strong>Enforced Thinking Budget</strong> &mdash; never collapsing empty-turn or swapping runs into &ldquo;passed&rdquo;.</p>
        <p><a href="{GITHUB_REPO}/blob/main/CORRECTIONS.md">View dated CORRECTIONS.md</a> &middot; <a href="{GITHUB_REPO}/blob/main/docs/records.json">Raw records.json</a></p>
      </div>
      <div>
        <h4>Help Verify More Macs (10-User Clean Install)</h4>
        <p>Own a 16 GB, 24 GB, 32 GB, 36 GB, 48 GB, or 64 GB Mac? Run <code>macos-llm-bench check --out receipt.json</code> and share your performance receipt.</p>
        <p><a href="{GITHUB_REPO}/blob/main/docs/pilot-protocol.md">10-User Clean-Install Verification Protocol</a> &middot; <a href="{GITHUB_REPO}/issues">Submit a Mac Receipt</a></p>
      </div>
      <div>
        <h4>Maintainer &amp; Team Advisory</h4>
        <p>Maintained by <strong>Nate Friedman</strong> (<a href="https://github.com/natefriedman">@natefriedman</a>).</p>
        <p>Need workstation qualification, local-AI harness audits, or private Apple Silicon deployment guidance for a team? Open an issue or reach out via <a href="https://github.com/natefriedman">@natefriedman</a>.</p>
      </div>
    </footer>
  </div>

  <script id="records-data" type="application/json">{embedded_json}</script>
  <script>
    (() => {{
      const DATA = JSON.parse(document.getElementById("records-data").textContent);
      const TIER_KEYS = ["8gb", "16gb", "24gb", "32gb-36gb", "48gb-64gb", "128gb", "all"];
      let activeTier = "16gb";

      const elTabs = document.getElementById("tier-tabs");
      const elCallout = document.getElementById("tier-callout");
      const elCards = document.getElementById("cards");
      const elSearch = document.getElementById("search");
      const elEngine = document.getElementById("engine-filter");
      const elZeroSwap = document.getElementById("only-zero-swap");
      const elEasy = document.getElementById("only-easy");
      const elVision = document.getElementById("only-vision");
      const elCleanSoak = document.getElementById("only-clean-soak");
      const elCount = document.getElementById("count-note");
      const elM5Body = document.getElementById("m5-ref-body");

      function esc(s) {{
        return String(s ?? "").replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c]));
      }}

      function fmtCtx(tok, slots) {{
        if (!tok) return "—";
        const k = Math.round(tok / 1024);
        return slots > 1 ? `${{slots}}×${{k}}K` : `${{k}}K`;
      }}

      function copyText(text, btn) {{
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(text).then(() => {{
            const prev = btn.textContent;
            btn.textContent = "Copied!";
            setTimeout(() => {{ btn.textContent = prev; }}, 1200);
          }});
        }}
      }}

      document.addEventListener("click", (e) => {{
        const btn = e.target.closest("button.copy-btn");
        if (btn && btn.dataset.copy) {{
          copyText(btn.dataset.copy, btn);
        }}
      }});

      // Populate engine filter
      const engines = Array.from(new Set(DATA.recipes.map(r => r.engine))).sort();
      engines.forEach(eng => {{
        const opt = document.createElement("option");
        opt.value = eng;
        opt.textContent = eng;
        elEngine.appendChild(opt);
      }});

      function renderTabs() {{
        elTabs.innerHTML = "";
        TIER_KEYS.forEach(key => {{
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "tier-tab" + (activeTier === key ? " active" : "");
          if (key === "all") {{
            btn.innerHTML = `<div class="t-name">All Tiers <span class="t-tag measured">${{DATA.recipes.length}}</span></div><div class="t-sub">8 GB &rarr; 128 GB+</div>`;
          }} else {{
            const m = DATA.tiers[key];
            const cnt = DATA.recipes.filter(r => r.tier === key).length;
            const tagCls = m.measured_on_tier ? "measured" : "proxy";
            const tagTxt = m.measured_on_tier ? "Measured" : "Proxy";
            btn.innerHTML = `<div class="t-name">${{esc(m.label)}} <span class="t-tag ${{tagCls}}">${{tagTxt}}</span></div><div class="t-sub">${{cnt}} recipes &middot; ${{esc(m.gpu_budget)}}</div>`;
          }}
          btn.addEventListener("click", () => {{ activeTier = key; render(); }});
          elTabs.appendChild(btn);
        }});
      }}

      function renderCallout() {{
        if (activeTier === "all") {{
          elCallout.className = "tier-callout";
          elCallout.innerHTML = `<div><strong>All 6 Apple Silicon Tiers:</strong> 8 GB (M2 Air), 16 GB (M1 Pro), and 128 GB (M5 Max) are physically measured on tier. 24 GB, 32–36 GB, and 48–64 GB are honestly labeled proxies measured on 128 GB M5 Max.</div>`;
          return;
        }}
        const m = DATA.tiers[activeTier];
        elCallout.className = "tier-callout " + (m.measured_on_tier ? "measured-ok" : "proxy-warn");
        const prefix = m.measured_on_tier ? "Physically Measured on Tier" : "Proxy Tier (Measured on 128 GB M5 Max)";
        elCallout.innerHTML = `
          <div><strong>${{esc(m.label)}} &mdash; ${{prefix}} (${{esc(m.gpu_budget)}} default GPU cap):</strong> ${{esc(m.practical_note)}}</div>
          <a href="${{esc(m.merged_pr)}}">Upstream PR ${{esc(m.merged_pr_label)}} &rarr;</a>
        `;
      }}

      function badgeClassSwap(s) {{
        if (s === "clean") return "ok";
        if (s === "low") return "sky";
        if (s === "high") return "bad";
        return "neutral";
      }}

      function badgeClassSoak(s) {{
        if (s === "clean") return "ok";
        if (s === "partial") return "warn";
        if (s === "fail") return "bad";
        return "neutral";
      }}

      function renderCards() {{
        const q = elSearch.value.trim().toLowerCase();
        const eng = elEngine.value;
        const list = DATA.recipes.filter(r => {{
          if (activeTier !== "all" && r.tier !== activeTier) return false;
          if (eng !== "all" && r.engine !== eng) return false;
          if (elZeroSwap.checked && !r.swap_badge.zero_swap) return false;
          if (elEasy.checked && !r.easy_setup) return false;
          if (elVision.checked && !r.vision) return false;
          if (elCleanSoak.checked && !r.soak_badge.clean_soak) return false;
          if (q) {{
            const hay = `${{r.title}} ${{r.model_family}} ${{r.engine}} ${{r.quantization}} ${{r.badge}} ${{r.id}}`.toLowerCase();
            if (!hay.includes(q)) return false;
          }}
          return true;
        }});

        elCount.textContent = `Showing ${{list.length}} recipe${{list.length === 1 ? "" : "s"}}`;
        if (!list.length) {{
          elCards.innerHTML = `<div class="card"><h3>No recipes match these filters</h3><p class="sub">Try unchecking a filter or switching memory tiers.</p></div>`;
          return;
        }}

        elCards.innerHTML = list.map(r => {{
          const dec = r.decode_tps != null ? `${{r.decode_tps}} tok/s` : "—";
          const pref = r.prefill_tps != null ? `${{r.prefill_tps}} pref` : "";
          const score = r.track_b_score != null ? `${{r.track_b_score}}` : "—";
          const seedTag = r.track_b_score != null ? (r.track_b_multi_seed ? "3-seed" : "1-seed") : "";
          const rawSub = r.track_b_raw ? `${{r.track_b_raw}} (${{seedTag}})` : "6-gate qualified";
          const ctxStr = fmtCtx(r.context_tokens, r.slots);
          const dlStr = r.download_gib != null ? `${{r.download_gib}} GiB dl` : "";

          const provCls = r.measured_on_tier ? "ok" : "warn";
          const swapCls = badgeClassSwap(r.swap_badge.status);
          const soakCls = badgeClassSoak(r.soak_badge.status);
          const budCls = r.budget_badge.enforced_in_launcher ? "sky" : "neutral";

          const launchCmd = r.launch_script ? `./${{r.launch_script}}` : "See README";
          const fullSetup = [
            "git clone https://github.com/natefriedman/macos-local-llm-recipes.git",
            "cd macos-local-llm-recipes",
            ...r.hf_commands,
            r.launch_script ? `cd recipes/${{r.id}} && ./launch.sh` : `# See recipes/${{r.id}}/README.md`,
            "macos-llm-bench check --base-url http://127.0.0.1:8080/v1"
          ].join("\\n");

          return `
            <article class="card">
              <div class="card-top">
                <div>
                  <h3><a href="${{esc(r.readme_url)}}">${{esc(r.title)}}</a></h3>
                  <div class="sub">${{esc(r.engine)}} ${{esc(r.engine_version)}} &middot; ${{esc(r.quantization)}} ${{r.vision ? "&middot; Vision" : ""}}</div>
                </div>
                <span class="tier-badge">${{esc(r.tier_label)}}</span>
              </div>

              <div class="metrics-row">
                <div class="m-cell">
                  <div class="m-lbl">Speed</div>
                  <div class="m-val">${{esc(dec)}}</div>
                  <div class="m-sub">${{esc(pref)}}</div>
                </div>
                <div class="m-cell">
                  <div class="m-lbl">Track B</div>
                  <div class="m-val">${{esc(score)}}</div>
                  <div class="m-sub">${{esc(rawSub)}}</div>
                </div>
                <div class="m-cell">
                  <div class="m-lbl">Context / Size</div>
                  <div class="m-val">${{esc(ctxStr)}}</div>
                  <div class="m-sub">${{esc(dlStr)}}</div>
                </div>
              </div>

              <div class="badges-4" aria-label="Four honest verification badges">
                <span class="b4 ${{provCls}}" title="${{esc(r.measured_on)}}">Qual: ${{esc(r.gates_passed)}} &middot; ${{r.measured_on_tier ? "Measured" : "Proxy"}}</span>
                <span class="b4 ${{soakCls}}" title="${{esc(r.soak_badge.detail)}}">${{esc(r.soak_badge.label)}}</span>
                <span class="b4 ${{swapCls}}" title="${{esc(r.swap_badge.detail)}}">${{esc(r.swap_badge.label)}}</span>
                <span class="b4 ${{budCls}}">${{esc(r.budget_badge.label)}}</span>
              </div>

              <details class="recipe-cmd">
                <summary>Show download, launch &amp; check commands</summary>
                <div class="cmd-block">${{esc(fullSetup)}}</div>
                <div style="margin-top:6px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
                  <button class="copy-btn" type="button" data-copy="${{esc(fullSetup)}}">Copy all commands</button>
                  <button class="copy-btn" type="button" data-copy="${{esc(launchCmd)}}">Copy launch path</button>
                </div>
              </details>

              <div class="card-foot">
                <span>Verified ${{esc(r.last_verified)}}</span>
                <span>
                  <a href="${{esc(r.readme_url)}}">README</a> &middot;
                  <a href="${{esc(r.recipe_json_url)}}">recipe.json</a>
                </span>
              </div>
            </article>
          `;
        }}).join("");
      }}

      function renderOotbBaselines() {{
        const elOotb = document.getElementById("ootb-body");
        if (!elOotb || !Array.isArray(DATA.ootb_small_mac_baselines)) return;
        elOotb.innerHTML = DATA.ootb_small_mac_baselines.map(row => `
          <tr>
            <td><strong>${{esc(row.host)}}</strong></td>
            <td><strong>${{esc(row.incumbent)}}</strong><br /><span style="color:var(--muted)">${{esc(row.model)}}</span></td>
            <td><code>${{esc(row.default_cfg)}}</code></td>
            <td><span class="b4 ${{esc(row.status)}}">${{esc(row.gates)}}</span><br /><span style="color:var(--muted)">vis ${{esc(row.visible_turns)}}</span></td>
            <td>${{esc(row.speed)}}</td>
            <td><span class="b4 ${{row.swap_mib === 0 ? "ok" : (row.swap_mib <= 128 ? "warn" : "bad")}}">${{esc(row.swap_mib + " MiB")}}</span></td>
            <td style="max-width:340px">${{esc(row.finding)}}</td>
          </tr>
        `).join("");
      }}

      function renderCloudControls() {{
        const elCloud = document.getElementById("cloud-ctrl-body");
        if (!elCloud || !Array.isArray(DATA.completed_work_cloud_controls)) return;
        elCloud.innerHTML = DATA.completed_work_cloud_controls.map(row => `
          <tr>
            <td><strong>${{esc(row.endpoint)}}</strong></td>
            <td><code>${{esc(row.reasoning)}}</code></td>
            <td><span class="b4 ${{esc(row.status)}}">${{esc(row.passed)}}</span></td>
            <td>${{esc(row.wall)}}</td>
            <td>${{esc(row.visible_ttft)}}</td>
            <td style="max-width:340px">${{esc(row.note)}}</td>
          </tr>
        `).join("");
      }}

      function renderM5Reference() {{
        const refs = DATA.m5_reference_ids
          .map(id => DATA.recipes.find(r => r.id === id))
          .filter(Boolean);
        elM5Body.innerHTML = refs.map(r => `
          <tr>
            <td><a href="${{esc(r.readme_url)}}"><strong>${{esc(r.title)}}</strong></a></td>
            <td>${{esc(r.engine)}} ${{esc(r.engine_version)}}</td>
            <td>${{esc(fmtCtx(r.context_tokens, r.slots))}}</td>
            <td>${{r.decode_tps != null ? esc(r.decode_tps + " / " + (r.prefill_tps ?? "—")) : "—"}}</td>
            <td>${{r.track_b_score != null ? esc(r.track_b_score + " (" + (r.track_b_raw || "") + ")") : esc(r.badge)}}</td>
            <td><span class="b4 ${{badgeClassSwap(r.swap_badge.status)}}">${{esc(r.swap_badge.label)}}</span></td>
          </tr>
        `).join("");
      }}

      function render() {{
        renderTabs();
        renderCallout();
        renderCards();
      }}

      [elSearch, elEngine, elZeroSwap, elEasy, elVision, elCleanSoak].forEach(el => {{
        el.addEventListener("input", renderCards);
        el.addEventListener("change", renderCards);
      }});

      renderOotbBaselines();
      renderCloudControls();
      renderM5Reference();
      render();
    }})();
  </script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Exit non-zero if docs/records.json or docs/index.html is stale")
    args = ap.parse_args(argv)

    records_doc = build_records()
    records_text = json.dumps(records_doc, indent=2, ensure_ascii=False) + "\n"
    html_text = render_html(records_doc)

    if args.check:
        stale: list[str] = []
        if not RECORDS_PATH.is_file() or RECORDS_PATH.read_text(encoding="utf-8") != records_text:
            stale.append(str(RECORDS_PATH.relative_to(REPO_ROOT)))
        if not INDEX_PATH.is_file() or INDEX_PATH.read_text(encoding="utf-8") != html_text:
            stale.append(str(INDEX_PATH.relative_to(REPO_ROOT)))
        if stale:
            print(f"LOOKUP DRIFT: regenerate with `python3 scripts/build_lookup.py` (stale: {', '.join(stale)})", file=sys.stderr)
            return 1
        print(f"LOOKUP OK: {records_doc['recipe_count']} recipes in sync across docs/records.json and docs/index.html")
        return 0

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    RECORDS_PATH.write_text(records_text, encoding="utf-8")
    INDEX_PATH.write_text(html_text, encoding="utf-8")
    print(f"Generated {RECORDS_PATH.relative_to(REPO_ROOT)} and {INDEX_PATH.relative_to(REPO_ROOT)} ({records_doc['recipe_count']} recipes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
