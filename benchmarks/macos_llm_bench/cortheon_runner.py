"""Path-independent runner wrapper for unmodified upstream ashhart/Cortheon benchmarks."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any

from .client import detect_model, normalize_base_url
from .telemetry import get_hardware_summary, sample_memory

MODES = {
    "doctor": ["doctor"],
    "aime25": ["bench", "aime25"],
    "lcb32": ["bench", "livecodebench"],
    "bcb30": ["bench", "bigcodebench"],
}


def run_cortheon(
    cortheon_dir: Path,
    mode: str,
    *,
    base_url: str | None = None,
    model: str | None = None,
    drafter_url: str | None = None,
    drafter_model: str | None = None,
    extra_args: list[str] | None = None,
    out_path: Path | None = None,
) -> dict[str, Any]:
    """Invoke unmodified upstream Cortheon CLI against a running local OpenAI-compatible server."""
    cortheon_bin = cortheon_dir / ".venv" / "bin" / "cortheon"
    if not cortheon_bin.is_file():
        raise FileNotFoundError(
            f"Cortheon CLI not found at {cortheon_bin}. Install upstream ashhart/Cortheon first "
            "(see recipes/128gb/cortheon-test-time-scaling/README.md)."
        )

    if mode not in MODES and mode != "specverify":
        raise ValueError(f"Unsupported Cortheon mode {mode!r}; expected one of: doctor, aime25, specverify, lcb32, bcb30")

    cmd = [str(cortheon_bin)]
    if mode == "doctor":
        cmd += ["doctor"]
    else:
        if not base_url:
            raise ValueError("--base-url is required for Cortheon benchmark modes.")
        v1_url = normalize_base_url(base_url) + "/v1"
        served = model or detect_model(base_url)
        if mode == "specverify":
            if not drafter_url:
                raise ValueError("--drafter-url is required for mode=specverify.")
            d_v1 = normalize_base_url(drafter_url) + "/v1"
            d_model = drafter_model or detect_model(drafter_url)
            cmd += [
                "bench",
                "aime25",
                "--spec-verify",
                "--drafter-url", d_v1,
                "--drafter-model", d_model,
                "--base-url", v1_url,
                "--model", served,
            ]
        else:
            cmd += [*MODES[mode], "--base-url", v1_url, "--model", served]

    if extra_args:
        cmd += list(extra_args)

    mem_before = sample_memory()
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(cortheon_dir), text=True, capture_output=True)
    wall_s = round(time.monotonic() - t0, 2)
    mem_after = sample_memory()

    report = {
        "suite": f"macos-llm-bench cortheon:{mode}",
        "command": cmd,
        "returncode": proc.returncode,
        "passed": proc.returncode == 0,
        "wall_s": wall_s,
        "swap_growth_mib": round(max(0.0, mem_after["swap_used_mib"] - mem_before["swap_used_mib"]), 2),
        "hardware": get_hardware_summary(),
        "stdout_tail": proc.stdout[-4000:],
        "stderr_tail": proc.stderr[-2000:],
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
