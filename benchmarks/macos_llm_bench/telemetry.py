"""Zero-sudo macOS hardware, unified memory, swap, and power telemetry."""

from __future__ import annotations

import platform
import re
import shutil
import subprocess
from typing import Any


def _run_text(cmd: list[str], timeout_s: float = 5.0) -> str:
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=timeout_s).strip()
    except Exception:
        return ""


def parse_vm_stat(text: str) -> dict[str, int]:
    """Parse macOS `vm_stat` output into page counts and page_size_bytes."""
    out: dict[str, int] = {"page_size_bytes": 16384}
    m = re.search(r"page size of (\d+) bytes", text)
    if m:
        out["page_size_bytes"] = int(m.group(1))
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        m2 = re.search(r"(\d+)", val)
        if m2:
            norm = re.sub(r"[^a-z0-9]+", "_", key.strip().lower()).strip("_")
            out[norm] = int(m2.group(1))
    return out


def parse_swapusage(text: str) -> dict[str, float]:
    """Parse `sysctl vm.swapusage` output into total/used/free MiB."""
    def _to_mib(val_str: str, unit: str) -> float:
        v = float(val_str)
        u = unit.upper()
        if u == "G":
            return v * 1024.0
        if u == "K":
            return v / 1024.0
        return v

    res = {"total_mib": 0.0, "used_mib": 0.0, "free_mib": 0.0}
    for key in ("total", "used", "free"):
        m = re.search(rf"{key}\s*=\s*([\d.]+)([KMG])", text, re.IGNORECASE)
        if m:
            res[f"{key}_mib"] = round(_to_mib(m.group(1), m.group(2)), 2)
    return res


def sample_memory() -> dict[str, Any]:
    """Sample current macOS swap, pageouts, and free disk (zero sudo)."""
    vm_text = _run_text(["vm_stat"])
    vm = parse_vm_stat(vm_text) if vm_text else {}
    swap_text = _run_text(["sysctl", "-n", "vm.swapusage"])
    swap = parse_swapusage(swap_text) if swap_text else {"total_mib": 0.0, "used_mib": 0.0, "free_mib": 0.0}
    disk = shutil.disk_usage("/")
    return {
        "swap_used_mib": swap["used_mib"],
        "swap_total_mib": swap["total_mib"],
        "pageouts": vm.get("pageouts", 0),
        "swapouts": vm.get("swapouts", 0),
        "page_size_bytes": vm.get("page_size_bytes", 16384),
        "free_disk_gib": round(disk.free / (1024**3), 2),
    }


def get_hardware_summary() -> dict[str, Any]:
    """Collect sanitized macOS Apple Silicon hardware metadata (no personal hostnames)."""
    mem_bytes_str = _run_text(["sysctl", "-n", "hw.memsize"])
    mem_gb = round(int(mem_bytes_str) / (1024**3)) if mem_bytes_str.isdigit() else None
    wired_str = _run_text(["sysctl", "-n", "iogpu.wired_limit_mb"])
    wired_mb = int(wired_str) if wired_str.isdigit() else 0
    brand = _run_text(["sysctl", "-n", "machdep.cpu.brand_string"]) or platform.processor()
    macos_ver = _run_text(["sw_vers", "-productVersion"]) or platform.mac_ver()[0]
    power_out = _run_text(["pmset", "-g", "batt"])
    on_ac = "AC Power" in power_out if power_out else None

    return {
        "os": platform.system(),
        "arch": platform.machine(),
        "macos_version": macos_ver,
        "chip": brand,
        "memory_gb": mem_gb,
        "iogpu_wired_limit_mb": wired_mb,
        "default_wired_cap": wired_mb == 0,
        "on_ac_power": on_ac,
    }
