#!/usr/bin/env python3
"""Read-only claims, schema, launcher-parity, and privacy CI checker for macos-local-llm-recipes.

Zero network calls, zero GPU usage, zero mutations. Exits 0 iff all checks pass.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

DEFAULT_HUB = Path(__file__).resolve().parents[2]
SCANNED_SUFFIXES = {".md", ".py", ".json", ".sh", ".toml", ".yml", ".yaml", ".txt", ".html"}
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

GENERIC_PERSONAL_PATH_RE = re.compile(
    r"(/Users/(?!<)[A-Za-z0-9._-]+|/Volumes/(?!<)[A-Za-z0-9._-]+|\b[A-Za-z0-9._%+-]+@gmail\.com\b)",
    re.IGNORECASE,
)
# SHA-256 digests of lowercased private lab identifiers (no plaintext personal strings in public code).
FORBIDDEN_TOKEN_SHA256 = frozenset({
    "67c0027b1965c95067116b696f98c15e5034da1dcba0f4b0906add4e5811f91a",
    "c65e853dbe1a5646c12b5cba80feeb6330fca28e3b4498df7d8a3b37cc77d7e6",
    "d2dc57decc5e557a598ab92a04de3667b0fa54bdd8b7fc8f348fd7d7e2d2b729",
    "dffca7322438e763d877f9a1bfd70477b99d2f4188c853c06ce571888bd7fe41",
})
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{4,}")

FORBIDDEN_CLAIMS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "withdrawn_glm_48_1",
        re.compile(r"(?<!\d)48\.1\s*(?:tok/s|@32K)|\"decode_32k_tps\"\s*:\s*48\.1\b", re.IGNORECASE),
        "Withdrawn GLM 48.1 tok/s single-prompt artifact; use merged 128K lab proof (31.7/618) or R8 lab (33.2/37.9).",
    ),
    (
        "retracted_omlx_11_8",
        re.compile(r"((?<!\d)11\.8\s*tok/s|do NOT use 0\.8\.4)", re.IGNORECASE),
        "Retracted cold-prefix oMLX 0.8.4 artifact; replace with dated correction citing warm 54.5 tok/s.",
    ),
    (
        "unmatched_qwen4_68_6",
        re.compile(r"\+68\.6%"),
        "Unmatched 128K-vs-256K Qwen4 percentage; matched 256K is 147.5 vs 126.9 (+16.2%, 1 run).",
    ),
    (
        "unmatched_rtx_6000_ada",
        re.compile(r"beats\s+rtx\s+6000\s+ada", re.IGNORECASE),
        "Remove unmatched RTX 6000 Ada claim.",
    ),
    (
        "exaggerated_multi_hour_soak",
        re.compile(r"\bmulti-hour\b", re.IGNORECASE),
        "Max single soak was 27.7 minutes; report exact soak duration instead of 'multi-hour'.",
    ),
    (
        "misattributed_tensorfold_author",
        re.compile(r"built by Grant Overton|\|\s*\*\*TensorFold\*\*[^|\n]*\|\s*Grant Overton", re.IGNORECASE),
        "TensorFold upstream is ashhart/TensorFold; only attribute grantoverton/TensorFold-pr to the specific EXL3 fork runs.",
    ),
    (
        "misattributed_slotstream_pr505",
        re.compile(r"We benchmarked `Slotstream v0\.2\.28`.*18\.7 tok/s", re.IGNORECASE | re.DOTALL),
        "Attribute PR #505's 18.7/153 baseline to carloslfu (PR #505) rather than presenting it as our own measurement.",
    ),
    (
        "inaccurate_bolt74b_soak",
        re.compile(r"15-min b12843 soak passed\s*\([^)]*0 failed", re.IGNORECASE),
        "Bolt-74B soak used b12600 launch.json and had 6 reqs / 4 passed / 1 quality failure / deadline expired.",
    ),
    (
        "unqualified_lfm3_vl_empty_soak",
        re.compile(r"51 turns,\s*0 errors(?!.*0/51 visible)", re.IGNORECASE),
        "M2 Air LFM3-VL-2B soak had 0/51 valid visible replies; never label as '0 errors' without visible-answer count.",
    ),
    (
        "masked_bolt_e4b_swap_393",
        re.compile(r'"swap_growth_mib"\s*:\s*393\.8\b'),
        "M2 Air Bolt-E4B swapped out 2,105.9–3,187.0 MiB (2.06–3.11 GiB), not 393.8 MiB net file growth.",
    ),
    (
        "fenced_uncensored_frr",
        re.compile(r"\b86/86\b.*(?:refusal|FRR)|false refusal rate.*86/86", re.IGNORECASE),
        "Fenced 86/86 FRR truncation artifact (max_tokens=1024 empty outputs).",
    ),
    (
        "undated_update_parenthetical",
        re.compile(r"\*\(Update\s*[—:-](?!\s*20\d\d-\d\d-\d\d)", re.IGNORECASE),
        "All public corrections/updates must carry an explicit ISO date (YYYY-MM-DD).",
    ),
)

BUDGET_FLAG_RE = re.compile(
    r"(?:--reasoning-budget|--thinking-budget|--thinking-token-budget|thinking_budget_tokens[\"':=\s]+|(?:THINKING|REASONING)_BUDGET:-?)[\s\"':=]*(\d+)"
)


def _check_privacy(hub: Path, failures: list[str]) -> None:
    for path in sorted(hub.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCANNED_SUFFIXES:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or ".venv" in path.parts:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(hub)
        m = GENERIC_PERSONAL_PATH_RE.search(txt)
        if m:
            failures.append(f"[privacy] {rel}: matched forbidden path/email pattern ({m.group(0)[:24]}...)")
            continue
        for tok in set(TOKEN_RE.findall(txt)):
            if hashlib.sha256(tok.lower().encode("utf-8")).hexdigest() in FORBIDDEN_TOKEN_SHA256:
                failures.append(f"[privacy] {rel}: matched hashed private identifier")
                break


def _check_forbidden_claims(hub: Path, failures: list[str]) -> None:
    for path in sorted(hub.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".json", ".sh", ".txt"}:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or ".venv" in path.parts:
            continue
        rel = path.relative_to(hub)
        if rel.name == "CORRECTIONS.md" or (len(rel.parts) >= 2 and rel.parts[0] == "benchmarks" and rel.parts[1] == "tests"):
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        for rule_id, pat, msg in FORBIDDEN_CLAIMS:
            if pat.search(txt):
                failures.append(f"[claim:{rule_id}] {rel}: {msg}")


def _check_recipes(hub: Path, failures: list[str]) -> None:
    recipes_dir = hub / "recipes"
    recipe_files = sorted(recipes_dir.glob("*/*/recipe.json"))
    if not recipe_files:
        failures.append("[schema] No recipes/*/*/recipe.json files found")
        return

    for rf in recipe_files:
        rdir = rf.parent
        rel = rdir.relative_to(hub)
        doc: dict[str, Any] = json.loads(rf.read_text(encoding="utf-8"))
        metrics: dict[str, Any] = doc.get("metrics") or {}
        readme_path = rdir / "README.md"
        launch_path = rdir / "launch.sh"
        readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else ""
        launch = launch_path.read_text(encoding="utf-8") if launch_path.is_file() else ""

        lv = doc.get("last_verified")
        if not isinstance(lv, str) or not ISO_DATE_RE.match(lv):
            failures.append(f"[schema:last_verified] {rel}/recipe.json: missing valid ISO 'last_verified' date")

        if "swap_out_mib" not in metrics:
            failures.append(f"[schema:swap_out] {rel}/recipe.json: missing explicit metrics.swap_out_mib field")

        dec = metrics.get("decode_tps")
        if dec is not None:
            dec_str = f"{dec}"
            if dec_str not in readme:
                failures.append(
                    f"[drift:speed] {rel}: recipe.json metrics.decode_tps={dec} does not appear in README.md"
                )

        soak_str = metrics.get("soak")
        if isinstance(soak_str, str) and soak_str.strip():
            has_vis = (
                "soak_visible_answers" in metrics
                or bool(re.search(r"\d+/\d+\s+visible|\d+\s+of\s+\d+\s+visible|visible\s+replies", soak_str, re.I))
            )
            if re.search(r"0\s+(?:errors|failed)", soak_str, re.I) and not has_vis:
                failures.append(
                    f"[claim:soak_visible] {rel}/recipe.json: metrics.soak reports 0 errors/failed without visible-answer count"
                )

        launch_budgets = {int(x) for x in BUDGET_FLAG_RE.findall(launch)}
        sampling = doc.get("sampling") or {}
        json_budget = (
            doc.get("thinking_budget")
            or sampling.get("thinking_budget")
            or sampling.get("reasoning_budget")
        )
        if json_budget is not None and launch_path.is_file() and doc.get("engine") != "cortheon":
            if int(json_budget) not in launch_budgets:
                failures.append(
                    f"[launcher:budget] {rel}/launch.sh: recipe.json budget={json_budget} missing from launch.sh (found {sorted(launch_budgets)})"
                )
        else:
            adv = set()
            for m in re.finditer(
                r"(?:--reasoning-budget|--thinking-budget|--thinking-token-budget)\s+(\d{3,5})|"
                r"\b(?:TB|RB)\s*=\s*(\d{3,5})\b",
                readme,
            ):
                val = int(m.group(1) or m.group(2))
                adv.add(val)
            if adv and launch_path.is_file() and doc.get("engine") != "cortheon":
                if not (adv & launch_budgets):
                    failures.append(
                        f"[launcher:budget] {rel}/launch.sh: README advertises budget {sorted(adv)} but launch.sh has {sorted(launch_budgets)}"
                    )
                elif len(adv) > 1 and launch_budgets and not adv.issubset(launch_budgets):
                    if re.search(r"Thinking Budget.*?4096", readme, re.I) and 3072 in launch_budgets and 4096 not in launch_budgets:
                        failures.append(
                            f"[launcher:budget_mismatch] {rel}: README advertises 4096 while launch.sh passes 3072"
                        )

        if launch_path.is_file():
            chk = subprocess.run(["bash", "-n", str(launch_path)], capture_output=True, text=True, check=False)
            if chk.returncode != 0:
                failures.append(f"[launcher:syntax] {rel}/launch.sh: bash -n failed: {chk.stderr.strip()}")


def _check_governance(hub: Path, failures: list[str]) -> None:
    corr = hub / "CORRECTIONS.md"
    if not corr.is_file():
        failures.append("[governance] Missing top-level CORRECTIONS.md")
    else:
        txt = corr.read_text(encoding="utf-8")
        if not re.search(r"20\d\d-\d\d-\d\d", txt):
            failures.append("[governance] CORRECTIONS.md has no dated YYYY-MM-DD entries")

    readme = (hub / "README.md").read_text(encoding="utf-8") if (hub / "README.md").is_file() else ""
    if "git clone" not in readme:
        failures.append("[governance] README.md missing 'git clone' quickstart command")
    if "Nate Friedman" not in readme:
        failures.append("[governance] README.md missing author attribution / contact block ('Nate Friedman')")

    credits = (hub / "CREDITS.md").read_text(encoding="utf-8") if (hub / "CREDITS.md").is_file() else ""
    if "ashhart/TensorFold" not in credits:
        failures.append("[attribution] CREDITS.md missing upstream TensorFold attribution (ashhart/TensorFold)")

    tf_guide = (hub / "engines" / "tensorfold.md").read_text(encoding="utf-8") if (hub / "engines" / "tensorfold.md").is_file() else ""
    if "ashhart/TensorFold" not in tf_guide:
        failures.append("[attribution] engines/tensorfold.md missing upstream TensorFold attribution (ashhart/TensorFold)")


def run_checks(hub: Path) -> list[str]:
    failures: list[str] = []
    _check_privacy(hub, failures)
    _check_forbidden_claims(hub, failures)
    _check_recipes(hub, failures)
    _check_governance(hub, failures)
    return failures


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hub", type=Path, default=DEFAULT_HUB, help="Path to repository root")
    ap.add_argument("--json", action="store_true", help="Emit JSON report")
    args = ap.parse_args(argv)

    hub = args.hub.resolve()
    if not hub.is_dir():
        print(f"ERROR: directory not found: {hub}", file=sys.stderr)
        return 2

    failures = run_checks(hub)
    if args.json:
        print(json.dumps({"hub": str(hub), "passed": len(failures) == 0, "failure_count": len(failures), "failures": failures}, indent=2))
    else:
        if failures:
            print(f"HUB CLAIMS CI FAILED ({len(failures)} issues):")
            for f in failures:
                print(f"  - {f}")
        else:
            print("HUB CLAIMS CI PASSED (0 issues)")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
