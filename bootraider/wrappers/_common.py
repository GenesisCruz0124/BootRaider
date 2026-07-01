"""Shared subprocess-streaming helper used by every external-tool wrapper."""
from __future__ import annotations

import shutil
import subprocess

from bootraider.core.log_parser import parse_line
from bootraider.core.worker import EmitLog, EmitProgress


class MissingBinaryError(RuntimeError):
    pass


def require_binary(name: str, hint: str = "") -> None:
    if shutil.which(name) is None:
        suffix = f" {hint}" if hint else ""
        raise MissingBinaryError(f"'{name}' was not found on PATH.{suffix}")


def stream_subprocess(cmd: list[str], emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert proc.stdout is not None
    for raw_line in proc.stdout:
        parsed = parse_line(raw_line)
        emit_log(parsed.level, parsed.text)
        if parsed.progress is not None:
            emit_progress(parsed.progress)
    returncode = proc.wait()
    if returncode != 0:
        raise RuntimeError(f"{cmd[0]} exited with status {returncode}")
