"""Stabilized 32-copy Metal memory bandwidth & FP16 GEMM hardware roofline probe."""

from __future__ import annotations

import json
import statistics
import time
from importlib.metadata import version
from pathlib import Path
from typing import Any

from .telemetry import get_hardware_summary


def classify_bandwidth(read_plus_write_gbs: float) -> str:
    """Translate measured R+W Metal bandwidth into plain-English Mac performance tier."""
    if read_plus_write_gbs >= 700:
        return "Ultra-class bandwidth (M2/M3/M5 Ultra) — runs 128 GB+ & 256 GB+ flagship models at top speed."
    if read_plus_write_gbs >= 420:
        return "Max-class flagship bandwidth (M4/M5 Max) — matches our M5 Max decode curves closely."
    if read_plus_write_gbs >= 240:
        return "Pro/Max mid-high bandwidth (M1–M3 Max, M4/M5 Pro) — ~50–75% of M5 Max decode; 1.4×–2× faster than M1 Pro."
    if read_plus_write_gbs >= 130:
        return "Pro-class bandwidth (M1/M2/M3 Pro, M5 Base) — matches our 16 GB M1 Pro baselines (~168.6 GB/s measured)."
    return "Air/Base-class bandwidth (M1–M4 Air/Mini) — fits all same-RAM recipes at ~0.4×–0.7× M1 Pro typing speed."


def run_metal_probe(repeats: int = 7, copy_iterations: int = 32, out_path: Path | None = None) -> dict[str, Any]:
    """Measure warmed Metal GPU buffer bandwidth (chained 32×256 MB copies) & FP16 GEMM."""
    try:
        import mlx.core as mx
    except ImportError as exc:
        raise RuntimeError(
            "The Metal probe requires Apple MLX. Install with: pip install -e '.[metal]'"
        ) from exc

    def _sample(op) -> list[float]:
        for _ in range(2):
            mx.eval(op())
            mx.synchronize()
        times = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            mx.eval(op())
            mx.synchronize()
            times.append(time.perf_counter() - t0)
        return times

    mx.set_default_device(mx.gpu)
    count = 64 * 1024 * 1024  # 256 MB of uint32
    source = mx.arange(count, dtype=mx.uint32)
    mx.eval(source)

    copy_kernel = mx.fast.metal_kernel(
        name="bench_buffer_copy",
        input_names=["src"],
        output_names=["dst"],
        source="uint i = thread_position_in_grid.x; dst[i] = src[i];",
    )

    def copy_once(buf):
        return copy_kernel(
            inputs=[buf],
            output_shapes=[buf.shape],
            output_dtypes=[buf.dtype],
            grid=(count, 1, 1),
            threadgroup=(256, 1, 1),
        )[0]

    check = copy_once(source)
    mx.eval(check)
    if check[0].item() != 0 or check[-1].item() != count - 1:
        raise RuntimeError("Metal buffer copy output verification failed.")
    del check

    def copy_burst():
        cur = source
        for _ in range(copy_iterations):
            cur = copy_once(cur)
        return cur

    copy_times = _sample(copy_burst)
    median_s = statistics.median(copy_times)
    bytes_copied = copy_iterations * source.nbytes
    rw_gbs = 2.0 * bytes_copied / median_s / 1e9

    del source
    mx.clear_cache()

    gemm_results = []
    for size in (4096, 8192):
        left = mx.random.normal((size, size), dtype=mx.float16)
        right = mx.random.normal((size, size), dtype=mx.float16)
        mx.eval(left, right)
        times = _sample(lambda: left @ right)
        gemm_results.append({
            "size": size,
            "dtype": "float16",
            "median_s": round(statistics.median(times), 5),
            "TFLOP_s": round(2.0 * (size**3) / statistics.median(times) / 1e12, 2),
        })
        del left, right
        mx.clear_cache()

    report = {
        "hardware": get_hardware_summary(),
        "mlx_version": version("mlx"),
        "copy_iterations": copy_iterations,
        "repeats": repeats,
        "payload_GB_s": round(bytes_copied / median_s / 1e9, 2),
        "read_plus_write_GB_s": round(rw_gbs, 2),
        "plain_english_tier": classify_bandwidth(rw_gbs),
        "gemm": gemm_results,
    }
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
