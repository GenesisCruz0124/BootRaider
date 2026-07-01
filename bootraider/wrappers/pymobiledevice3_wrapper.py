"""Wraps the `pymobiledevice3` CLI (installed as a dependency) to detect
connected devices and their mode/chip, read lockdown info, and drive a
signed-firmware erase/restore.

We shell out to the CLI rather than importing pymobiledevice3's internal
classes directly: the CLI is the stable, documented surface, while the
internal module layout changes between releases.
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass

from bootraider.core.worker import EmitLog, EmitProgress
from bootraider.wrappers._common import stream_subprocess

BINARY = "pymobiledevice3"


@dataclass(frozen=True)
class ConnectedDevice:
    mode: str          # "normal", "recovery", or "dfu"
    product_type: str  # e.g. "iPhone11,8"
    cpid: str | None    # e.g. "0x8020", only available in recovery/dfu


def _run_json(args: list[str]) -> dict:
    result = subprocess.run(
        [BINARY, *args],
        capture_output=True, text=True, timeout=30, check=True,
    )
    return json.loads(result.stdout)


def detect_device() -> ConnectedDevice | None:
    """Return info about whatever device is connected, or None."""
    try:
        info = _run_json(["usbmux", "list", "--usb", "--format", "json"])
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        info = None

    if info:
        first = info[0] if isinstance(info, list) and info else None
        if first:
            return ConnectedDevice(mode="normal", product_type=first.get("ProductType", "unknown"), cpid=None)

    try:
        irecv_info = _run_json(["irecv", "info", "--format", "json"])
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None

    mode = "dfu" if irecv_info.get("MODE") == "DFU" else "recovery"
    return ConnectedDevice(
        mode=mode,
        product_type=irecv_info.get("PRODUCT", "unknown"),
        cpid=irecv_info.get("CPID"),
    )


def read_lockdown_info() -> dict:
    return _run_json(["lockdown", "info", "--format", "json"])


def boot_diagnostics(emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    """Boot the connected device into diagnostics mode."""
    stream_subprocess([BINARY, "irecv", "boot", "diagnostics"], emit_log, emit_progress)


def restore_erase(ipsw_path: str, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    """Perform a full erase/restore using an Apple-signed IPSW."""
    stream_subprocess([BINARY, "restore", "restore", "--erase", ipsw_path], emit_log, emit_progress)
