"""Wraps `usbliter8ctl`, the small post-exploitation control CLI that ships
with prdgmshift/usbliter8 (https://github.com/prdgmshift/usbliter8).

usbliter8 itself is firmware that runs on an external RP2350 microcontroller
board wired into a Lightning/USB breakout cable - it exploits the device's
SecureROM the instant an A12/A13 device connects to the board in DFU mode.
There is no software-only path: a normal PC-to-phone USB cable cannot
trigger it. This wrapper only drives usbliter8ctl's `boot`/`demote`
commands, which talk to the device *after* the board has already pwned it.
See docs/HARDWARE_NOTES.md.
"""
from __future__ import annotations

from bootraider.core.worker import EmitLog, EmitProgress
from bootraider.wrappers._common import require_binary, stream_subprocess

BINARY = "usbliter8ctl"
HARDWARE_REQUIRED_MESSAGE = (
    "A12/A13 pwn requires an external usbliter8 RP2350 board wired into a "
    "Lightning/USB breakout cable - a regular cable and software alone "
    "cannot exploit this chip. Build the board per "
    "https://github.com/prdgmshift/usbliter8, connect the device to the "
    "board's exploit port in DFU mode, then use the buttons below for "
    "post-exploit control once the board reports success."
)


def boot_iboot(emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    require_binary(BINARY, "See https://github.com/prdgmshift/usbliter8 for usbliter8ctl.")
    stream_subprocess([BINARY, "boot"], emit_log, emit_progress)


def demote(emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    require_binary(BINARY, "See https://github.com/prdgmshift/usbliter8 for usbliter8ctl.")
    stream_subprocess([BINARY, "demote"], emit_log, emit_progress)
