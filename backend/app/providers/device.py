"""Honest device information. Never claims Snapdragon/NPU unless evidence exists."""
from __future__ import annotations

import os
import platform


def device_info() -> dict:
    proc = platform.processor() or ""
    machine = platform.machine() or ""
    arm64 = machine.lower() in {"arm64", "aarch64"}
    qualcomm_string = "qualcomm" in proc.lower() or "snapdragon" in proc.lower()
    return {
        "os": f"{platform.system()} {platform.release()}",
        "machine": machine,
        "processor": proc or "unknown",
        "python": platform.python_version(),
        "logical_cpus": os.cpu_count(),
        "arm64": arm64,
        "qualcomm_cpu_string_detected": qualcomm_string,
        "snapdragon_status": (
            "Qualcomm CPU string detected (NPU use still unverified)" if qualcomm_string
            else "Not detected on this device (running on a non-Snapdragon or unidentified CPU)"
        ),
    }
