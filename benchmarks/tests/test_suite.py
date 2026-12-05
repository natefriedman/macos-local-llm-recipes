"""Offline verification suite for macos-local-llm-recipes and macos-llm-bench.

Run with either `pytest benchmarks/tests/` or zero-dependency `python3 benchmarks/tests/test_suite.py`.
"""

from __future__ import annotations

import hashlib
import http.server
import json
import os
import re
import socketserver
import stat
import subprocess
import sys
import threading
import time
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[2]
BENCH_DIR = REPO_ROOT / "benchmarks"
if str(BENCH_DIR) not in sys.path:
    sys.path.insert(0, str(BENCH_DIR))

from macos_llm_bench import (  # noqa: E402
    check_cmd,
    client,
    concurrency,
    metal_probe,
    readiness,
    sandbox,
    soak,
    telemetry,
    track_b_16gb,
    track_b_frontier,
)

RECIPES_DIR = REPO_ROOT / "recipes"

REQUIRED_RECIPE_KEYS = {
    "schema_version",
    "id",
    "tier",
    "title",
    "badge",
    "model_family",
    "served_alias",
    "quantization",
    "engine",
    "engine_version",
    "context_tokens",
    "slots",
    "vision",
    "download_gib",
    "peak_rss_gib",
    "zero_sudo",
    "measured_on",
    "provenance",
    "chip_notes",
    "weights",
    "sampling",
    "metrics",
}

VALID_TIERS = {"8gb", "16gb", "24gb", "32gb-36gb", "48gb-64gb", "128gb"}
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
GENERIC_PERSONAL_PATH_RE = re.compile(
    r"(/Users/(?!<)[A-Za-z0-9._-]+|/Volumes/(?!<)[A-Za-z0-9._-]+|\b[A-Za-z0-9._%+-]+@gmail\.com\b)",
    re.IGNORECASE,
)
# SHA-256 digests of lowercased private lab identifiers (hashed so no personal strings sit in public code).
FORBIDDEN_TOKEN_SHA256 = frozenset({
    "67c0027b1965c95067116b696f98c15e5034da1dcba0f4b0906add4e5811f91a",
    "c65e853dbe1a5646c12b5cba80feeb6330fca28e3b4498df7d8a3b37cc77d7e6",
    "d2dc57decc5e557a598ab92a04de3667b0fa54bdd8b7fc8f348fd7d7e2d2b729",
    "dffca7322438e763d877f9a1bfd70477b99d2f4188c853c06ce571888bd7fe41",
})
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{4,}")
SCANNED_SUFFIXES = {".md", ".py", ".json", ".sh", ".toml", ".yml", ".yaml", ".txt", ".html"}


def _has_personal_leak(txt: str) -> str | None:
    m = GENERIC_PERSONAL_PATH_RE.search(txt)
    if m:
        return f"matched forbidden path/email pattern ({m.group(0)[:24]}...)"
    for tok in set(TOKEN_RE.findall(txt)):
        if hashlib.sha256(tok.lower().encode("utf-8")).hexdigest() in FORBIDDEN_TOKEN_SHA256:
            return "matched hashed private identifier"
    return None


def test_all_recipes_valid_schema_and_pins() -> None:
    recipe_files = sorted(RECIPES_DIR.glob("*/*/recipe.json"))
    assert len(recipe_files) >= 38, f"Expected >=38 recipe.json files, found {len(recipe_files)}"

    seen_ids: set[str] = set()
    for rf in recipe_files:
        tier = rf.parents[1].name
        slug = rf.parent.name
        assert tier in VALID_TIERS
        data = json.loads(rf.read_text(encoding="utf-8"))
        missing = REQUIRED_RECIPE_KEYS - set(data.keys())
        assert not missing, f"{rf}: missing keys {missing}"
        assert data["id"] == f"{tier}/{slug}"
        assert data["id"] not in seen_ids
        seen_ids.add(data["id"])
        assert data["zero_sudo"] is True
        min_ctx = 32768 if tier == "8gb" else 65536
        assert data["context_tokens"] >= min_ctx, f"{rf}: context_tokens {data['context_tokens']} < {min_ctx}"
        assert isinstance(data["weights"], list) and len(data["weights"]) >= 1
        for w in data["weights"]:
            assert "/" in w["repo"], f"{rf}: invalid HF repo {w['repo']}"
            assert SHA40_RE.match(w["revision"]), f"{rf}: invalid 40-char SHA {w['revision']}"
        assert (rf.parent / "README.md").is_file(), f"Missing README.md next to {rf}"
        assert list(rf.parent.glob("*.sh")), f"Missing launch script next to {rf}"


def test_all_launch_scripts_executable_and_valid_bash() -> None:
    recipe_files = sorted(RECIPES_DIR.glob("*/*/recipe.json"))
    scripts = sorted(RECIPES_DIR.glob("*/*/*.sh"))
    assert len(scripts) >= len(recipe_files), (
        f"Expected at least {len(recipe_files)} launch scripts, found {len(scripts)}"
    )
    for sh in scripts:
        mode = sh.stat().st_mode
        assert mode & stat.S_IXUSR, f"{sh} is not executable"
        res = subprocess.run(["bash", "-n", str(sh)], capture_output=True, text=True)
        assert res.returncode == 0, f"bash -n failed for {sh}: {res.stderr}"
        if sh.name == "launch.sh":
            p = subprocess.run([str(sh), "--print-command"], capture_output=True, text=True)
            assert p.returncode == 0 and p.stdout.strip(), f"--print-command failed for {sh}: {p.stderr}"


def test_no_personal_paths_or_broken_relative_markdown_links() -> None:
    md_files = sorted(REPO_ROOT.rglob("*.md"))
    assert len(md_files) >= 35
    link_re = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for target in link_re.findall(txt):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md.parent / target).resolve()
            assert resolved.exists(), f"Broken link in {md}: {target} -> {resolved}"

    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCANNED_SUFFIXES:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or ".venv" in path.parts:
            continue
        txt = path.read_text(encoding="utf-8", errors="ignore")
        leak = _has_personal_leak(txt)
        assert leak is None, f"Personal identifier leak in {path.relative_to(REPO_ROOT)}: {leak}"


def test_telemetry_and_url_helpers() -> None:
    sample_vm = (
        "Mach Virtual Memory Statistics: (page size of 16384 bytes)\n"
        "Pages free:                               12345.\n"
        "Pageouts:                                 716.\n"
        "Swapouts:                                 0.\n"
    )
    parsed_vm = telemetry.parse_vm_stat(sample_vm)
    assert parsed_vm["page_size_bytes"] == 16384
    assert parsed_vm["pageouts"] == 716
    assert parsed_vm["swapouts"] == 0

    sample_swap = "total = 2048.00M  used = 128.50M  free = 1919.50M  (encrypted)"
    parsed_swap = telemetry.parse_swapusage(sample_swap)
    assert parsed_swap["total_mib"] == 2048.0
    assert parsed_swap["used_mib"] == 128.5

    assert client.normalize_base_url("http://127.0.0.1:8080/v1/") == "http://127.0.0.1:8080"
    assert client.normalize_base_url("http://127.0.0.1:8080") == "http://127.0.0.1:8080"
    assert "Max-class" in metal_probe.classify_bandwidth(524.6)
    assert "Pro-class" in metal_probe.classify_bandwidth(168.6)


def test_track_b_16gb_self_test() -> None:
    assert track_b_16gb.run_self_test() == 0


def test_track_b_frontier_self_test() -> None:
    assert track_b_frontier.run_self_test() == 0


def test_sandbox_blocks_network_and_home_access() -> None:
    if sys.platform != "darwin":
        try:
            sandbox.run_sandboxed_python("print('ok')\n", timeout=3)
            raise AssertionError("Expected fail-closed RuntimeError on non-macOS")
        except RuntimeError as exc:
            assert "sandbox_unavailable" in str(exc)
        return

    home = os.path.realpath(os.path.expanduser("~"))
    env_key = "MACOS_LLM_BENCH_SANDBOX_SECRET"
    prev = os.environ.get(env_key)
    os.environ[env_key] = "must_not_leak"
    try:
        # Network connect and bind must fail
        r_net = sandbox.run_sandboxed_python(
            "import socket\ns = socket.socket()\ns.settimeout(1)\ns.connect(('1.1.1.1', 53))\n",
            timeout=5,
        )
        assert r_net.returncode != 0, "Sandbox allowed outbound socket connect"

        r_bind = sandbox.run_sandboxed_python(
            "import socket\ns = socket.socket()\ns.bind(('127.0.0.1', 0))\n",
            timeout=5,
        )
        assert r_bind.returncode != 0, "Sandbox allowed local socket bind"

        # Reading home dir or writing into home dir must fail
        r_home_read = sandbox.run_sandboxed_python(
            f"import os\nos.listdir({home!r})\n",
            timeout=5,
        )
        assert r_home_read.returncode != 0, "Sandbox allowed reading home directory"

        probe = os.path.join(home, ".macos_llm_bench_sb_probe")
        r_home_write = sandbox.run_sandboxed_python(
            f"open({probe!r}, 'w').write('x')\n",
            timeout=5,
        )
        assert r_home_write.returncode != 0 and not os.path.exists(probe), "Sandbox allowed writing home directory"

        # Subprocess execution must fail
        r_fork = sandbox.run_sandboxed_python(
            "import subprocess\nsubprocess.check_output(['/bin/ls', '/'])\n",
            timeout=5,
        )
        assert r_fork.returncode != 0, "Sandbox allowed spawning subprocess"

        # Pure stdlib execution must succeed with scrubbed environment
        r_ok = sandbox.run_sandboxed_python(
            f"import os, math\nassert {env_key!r} not in os.environ\nprint('OK', math.gcd(42, 18))\n",
            timeout=5,
        )
        assert r_ok.returncode == 0 and "OK 6" in r_ok.stdout, f"Pure stdlib failed: {r_ok.stderr}"
    finally:
        if prev is None:
            os.environ.pop(env_key, None)
        else:
            os.environ[env_key] = prev


def test_cli_help_and_version() -> None:
    env = dict(os.environ, PYTHONPATH=str(BENCH_DIR))
    res = subprocess.run([sys.executable, "-m", "macos_llm_bench.cli", "--help"], capture_output=True, text=True, env=env)
    assert res.returncode == 0
    for sub in ("check", "metal", "readiness", "track-b-16gb", "track-b-frontier", "soak", "concurrency", "cortheon"):
        assert sub in res.stdout


def test_read_only_check_command() -> None:
    def _fake_stream_ok(base_url, model, messages, **kwargs):
        last = messages[-1]["content"]
        if "90 miles" in last:
            return {
                "content": "FINAL: 60",
                "reasoning": "90 / 1.5 = 60",
                "finish_reason": "stop",
                "prompt_tokens": 32,
                "completion_tokens": 24,
                "ttft_s": 0.08,
                "visible_ttft_s": 0.25,
                "decode_tps": 52.0,
                "prefill_tps": 400.0,
            }
        return {
            "content": "ALPHA_CODE=CEDAR-7429 BETA_CODE=QUARTZ-3185\n- Bandwidth governs decode.",
            "reasoning": "",
            "finish_reason": "stop",
            "prompt_tokens": 2048,
            "completion_tokens": 48,
            "ttft_s": 0.4,
            "visible_ttft_s": 0.42,
            "decode_tps": 48.5,
            "prefill_tps": 5120.0,
        }

    def _fake_chat_tool(base_url, model, messages, **kwargs):
        return {
            "content": "",
            "reasoning": "",
            "tool_calls": [
                {
                    "id": "call_1",
                    "type": "function",
                    "function": {
                        "name": "lookup_flight_gate",
                        "arguments": json.dumps({"flight_code": "UA418", "airport": "SFO"}),
                    },
                }
            ],
            "finish_reason": "tool_calls",
        }

    hw_stub = {
        "os": "Darwin",
        "arch": "arm64",
        "macos_version": "15.8.3",
        "chip": "Apple M1 Pro",
        "memory_gb": 16,
        "iogpu_wired_limit_mb": 0,
        "default_wired_cap": True,
        "on_ac_power": True,
    }
    mem_clean = {"swapouts": 100, "page_size_bytes": 16384, "free_disk_gib": 80.0}
    mem_spike = {"swapouts": 20000, "page_size_bytes": 16384, "free_disk_gib": 80.0}

    with (
        mock.patch.object(check_cmd, "get_hardware_summary", return_value=hw_stub),
        mock.patch.object(check_cmd, "detect_model", return_value="mock-model"),
        mock.patch.object(check_cmd, "stream_chat_completion", side_effect=_fake_stream_ok),
        mock.patch.object(check_cmd, "chat_completion", side_effect=_fake_chat_tool),
        mock.patch.object(check_cmd, "sample_memory", side_effect=[mem_clean, mem_clean]),
    ):
        r = check_cmd.run_check("http://127.0.0.1:11434/v1", passes=2)
        assert r["status"] == "passed"
        assert r["read_only"] is True and r["executes_model_code"] is False
        assert r["checks"]["visible_answers_ok"] is True
        assert r["checks"]["tools_ok"] is True
        assert r["checks"]["swap_out_ok"] is True
        assert r["swap_out_mib"] == 0.0
        assert r["decode_tps"]["n"] == 2
        txt = check_cmd.format_check_report(r)
        assert "[PASS] Visible Answers" in txt and "PASS (all 4 checks clean)" in txt

    # Reasoning-only empty visible content must fail with actionable budget advice
    def _fake_stream_empty(base_url, model, messages, **kwargs):
        return {
            "content": "",
            "reasoning": "long endless thinking...",
            "finish_reason": "length",
            "prompt_tokens": 100,
            "completion_tokens": 2048,
            "ttft_s": 0.1,
            "visible_ttft_s": None,
            "decode_tps": 40.0,
            "prefill_tps": 500.0,
        }

    with (
        mock.patch.object(check_cmd, "get_hardware_summary", return_value=hw_stub),
        mock.patch.object(check_cmd, "detect_model", return_value="mock-model"),
        mock.patch.object(check_cmd, "stream_chat_completion", side_effect=_fake_stream_empty),
        mock.patch.object(check_cmd, "chat_completion", side_effect=_fake_chat_tool),
        mock.patch.object(check_cmd, "sample_memory", side_effect=[mem_clean, mem_spike]),
    ):
        r_bad = check_cmd.run_check("http://127.0.0.1:8080/v1", passes=1)
        assert r_bad["status"] == "issues_found"
        assert r_bad["checks"]["visible_answers_ok"] is False
        assert r_bad["checks"]["swap_out_ok"] is False
        assert any("reasoning-budget" in tip for tip in r_bad["advice"])
        assert any("swapped out" in tip for tip in r_bad["advice"])

    # Detect-only must never send completions
    with (
        mock.patch.object(check_cmd, "get_hardware_summary", return_value=hw_stub),
        mock.patch.object(check_cmd, "sample_memory", return_value=mem_clean),
        mock.patch.object(check_cmd, "detect_running_servers", return_value=[]),
        mock.patch.object(check_cmd, "stream_chat_completion", side_effect=AssertionError("must not infer")),
    ):
        r_det = check_cmd.run_check(detect_only=True)
        assert r_det["status"] == "no_server_detected"
        assert r_det["hardware"]["recommended_tier"] == "16gb"


def test_lookup_records_and_html_in_sync() -> None:
    res = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "build_lookup.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, f"Lookup build drift: {res.stderr or res.stdout}"


def test_readiness_soak_and_concurrency_logic() -> None:
    def _fake_chat(base_url, model, messages, **kwargs):
        last = messages[-1]["content"]
        if kwargs.get("tools"):
            return {
                "content": "",
                "reasoning": "",
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "lookup_flight_gate",
                            "arguments": json.dumps({"flight_code": "UA418", "airport": "SFO"}),
                        },
                    }
                ],
                "finish_reason": "tool_calls",
                "wall_s": 0.12,
            }
        if "90 miles" in last:
            return {
                "content": "FINAL: 60",
                "reasoning": "90 / 1.5 = 60 mph",
                "tool_calls": [],
                "finish_reason": "stop",
                "wall_s": 0.15,
            }
        return {
            "content": "Apple Silicon unified memory lets CPU and Metal GPU share one high-bandwidth pool.",
            "reasoning": "",
            "tool_calls": [],
            "finish_reason": "stop",
            "wall_s": 0.1,
        }

    call_idx = {"n": 0}

    def _fake_stream(base_url, model, messages, **kwargs):
        call_idx["n"] += 1
        last = messages[-1]["content"]
        if "ALPHA_CODE" in last:
            return {
                "content": "ALPHA_CODE=CEDAR-7429 BETA_CODE=QUARTZ-3185 GAMMA_CODE=ORBIT-9061",
                "reasoning": "",
                "finish_reason": "stop",
                "prompt_tokens": 1200,
                "completion_tokens": 40,
                "sse_chunks": 20,
                "wall_s": 0.8,
                "ttft_s": 1.0 if call_idx["n"] <= 2 else 0.1,
                "gen_s": 0.4,
                "decode_tps": 64.5,
                "prefill_tps": 1200.0,
            }
        return {
            "content": "Apple Silicon unified memory delivers fast local LLM decode." * 12,
            "reasoning": "",
            "finish_reason": "stop",
            "prompt_tokens": 32,
            "completion_tokens": 128,
            "sse_chunks": 64,
            "wall_s": 1.5,
            "ttft_s": 0.08,
            "gen_s": 1.42,
            "decode_tps": 90.1,
            "prefill_tps": 400.0,
        }

    with (
        mock.patch.object(readiness, "detect_model", return_value="mock-model"),
        mock.patch.object(readiness, "chat_completion", side_effect=_fake_chat),
        mock.patch.object(readiness, "stream_chat_completion", side_effect=_fake_stream),
        mock.patch.object(soak, "detect_model", return_value="mock-model"),
        mock.patch.object(soak, "stream_chat_completion", side_effect=_fake_stream),
        mock.patch.object(concurrency, "detect_model", return_value="mock-model"),
        mock.patch.object(concurrency, "stream_chat_completion", side_effect=_fake_stream),
    ):
        r = readiness.run_readiness("http://127.0.0.1:8080/v1", context_tokens=1024, min_decode_tps=15.0)
        assert r["all_passed"] is True
        assert r["passed_count"] == 6

        s = soak.run_soak("http://127.0.0.1:8080/v1", minutes=0.01, context_tokens=1024, prefix_cache_replay=True)
        assert s["passed"] is True
        assert s["turns_completed"] == 3

        c2 = concurrency.run_two_client_hol("http://127.0.0.1:8080/v1", long_context_tokens=1024, stagger_s=0.01)
        assert c2["recall_intact"] is True

        cp = concurrency.run_parallel_shootout("http://127.0.0.1:8080/v1", concurrency=2, max_tokens=64)
        assert cp["total_completion_tokens"] == 256


class _MockOpenAIHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def do_GET(self) -> None:
        body = json.dumps({"object": "list", "data": [{"id": "mock-http-model"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def test_http_client_loopback_if_permitted() -> None:
    class _ThreadedTCP(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True

    try:
        srv = _ThreadedTCP(("127.0.0.1", 0), _MockOpenAIHandler)
    except PermissionError:
        return
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        try:
            assert client.detect_model(f"http://127.0.0.1:{port}/v1") == "mock-http-model"
        except Exception as exc:
            if "Operation not permitted" in str(exc):
                return
            raise
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    tests = [name for name in sorted(globals()) if name.startswith("test_")]
    passed = 0
    for name in tests:
        globals()[name]()
        passed += 1
        print(f"PASS  {name}")
    print(f"\nAll {passed}/{len(tests)} verification checks passed!")
