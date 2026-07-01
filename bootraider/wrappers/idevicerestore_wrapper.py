"""Optional alternate erase/restore backend using the battle-tested
libimobiledevice `idevicerestore` C tool, for users who prefer it over
pymobiledevice3's Python restore implementation.
"""
from __future__ import annotations

from bootraider.core.worker import EmitLog, EmitProgress
from bootraider.wrappers._common import require_binary, stream_subprocess

BINARY = "idevicerestore"
INSTALL_HINT = "Install libimobiledevice's idevicerestore and ensure it's on PATH."


def erase(ipsw_path: str, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    require_binary(BINARY, INSTALL_HINT)
    stream_subprocess([BINARY, "--erase", ipsw_path], emit_log, emit_progress)
