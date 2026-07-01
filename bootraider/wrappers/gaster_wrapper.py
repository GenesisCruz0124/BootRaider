"""Wraps the `gaster` checkm8 utility (0x7ff/gaster) for A8-A11 + T2 devices.

gaster is a separate binary the user builds/installs themselves; BootRaider
never bundles or reimplements the exploit.
"""
from __future__ import annotations

from bootraider.core.worker import EmitLog, EmitProgress
from bootraider.wrappers._common import require_binary, stream_subprocess

BINARY = "gaster"
INSTALL_HINT = "Install it from https://github.com/0x7ff/gaster and ensure it's on PATH."


def pwn(emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    require_binary(BINARY, INSTALL_HINT)
    stream_subprocess([BINARY, "pwn"], emit_log, emit_progress)


def reset(emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    require_binary(BINARY, INSTALL_HINT)
    stream_subprocess([BINARY, "reset"], emit_log, emit_progress)
