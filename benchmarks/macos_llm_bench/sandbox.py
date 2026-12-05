"""Fail-closed macOS sandbox-exec worker for executing LLM-generated Python safely."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def run_sandboxed_python(script: str, *, timeout: int = 6) -> subprocess.CompletedProcess[str]:
    """Run Python code in a fail-closed macOS sandbox-exec worker.

    Blocks all network access, all filesystem writes, process spawning, and all
    filesystem reads outside the temporary task directory and Python system paths.
    Raises RuntimeError if macOS sandbox-exec is unavailable.
    """
    sb = "/usr/bin/sandbox-exec"
    if sys.platform != "darwin" or not os.path.isfile(sb):
        raise RuntimeError("sandbox_unavailable: macOS /usr/bin/sandbox-exec required to execute untrusted code")

    with tempfile.TemporaryDirectory(prefix="macos_llm_bench_sb_") as td:
        real_td = os.path.realpath(td)
        script_path = os.path.join(real_td, "solution.py")
        Path(script_path).write_text(script, encoding="utf-8")

        allow_roots = {
            real_td,
            os.path.realpath(sys.prefix),
            os.path.realpath(sys.base_prefix),
            os.path.realpath(os.path.dirname(sys.executable)),
        }
        for parent in Path(os.path.realpath(sys.executable)).parents:
            if parent.name in ("Frameworks", "Cellar", "Python.framework", "Versions") or str(parent) in (
                "/opt/homebrew",
                "/usr/local",
            ):
                allow_roots.add(str(parent))

        def _esc(val: str) -> str:
            return val.replace("\\", "\\\\").replace('"', '\\"')

        subpaths = "\n".join(f'  (subpath "{_esc(r)}")' for r in sorted(allow_roots) if r and r != "/")
        profile = (
            "(version 1)\n"
            "(deny default)\n"
            "(allow process-exec* sysctl-read mach-lookup file-read-metadata)\n"
            "(allow file-read*\n"
            '  (literal "/")\n'
            '  (literal "/dev/null")\n'
            '  (literal "/dev/urandom")\n'
            '  (literal "/dev/random")\n'
            '  (literal "/dev/dtracehelper")\n'
            '  (subpath "/System")\n'
            '  (subpath "/usr")\n'
            '  (subpath "/bin")\n'
            '  (subpath "/opt/homebrew")\n'
            '  (subpath "/Library/Frameworks")\n'
            '  (subpath "/private/etc")\n'
            f"{subpaths}\n"
            ")\n"
            "(deny network*)\n"
            "(deny file-write*)\n"
        )
        env = {
            "PATH": "/usr/bin:/bin",
            "HOME": real_td,
            "TMPDIR": real_td,
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
        }
        return subprocess.run(
            [sb, "-p", profile, sys.executable, "-I", "-B", script_path],
            cwd=real_td,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
