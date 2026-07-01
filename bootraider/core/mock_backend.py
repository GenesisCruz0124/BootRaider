"""Backend that replays canned log output instead of talking to hardware,
so BootRaider's UI and log console are demoable with no device attached.
"""
from __future__ import annotations

import time
from importlib import resources

from bootraider.core.device_backend import DeviceBackend
from bootraider.core.log_parser import parse_line
from bootraider.core.worker import EmitLog, EmitProgress

LINE_DELAY_SECONDS = 0.15
MOCK_STATUS = "Connected: iPhone11,8 (DFU) [simulated]"


def _replay(log_name: str, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
    raw = resources.files("bootraider.resources.mock_logs").joinpath(log_name).read_text()
    for line in raw.splitlines():
        if not line.strip():
            continue
        parsed = parse_line(line)
        emit_log(parsed.level, parsed.text)
        if parsed.progress is not None:
            emit_progress(parsed.progress)
        time.sleep(LINE_DELAY_SECONDS)


class MockBackend(DeviceBackend):
    def connection_status(self) -> str:
        return MOCK_STATUS

    def pwn(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        _replay("pwn_checkm8.log", emit_log, emit_progress)

    def erase(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        _replay("erase.log", emit_log, emit_progress)

    def boot_diag(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        _replay("boot_diag.log", emit_log, emit_progress)

    def read_ios(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        _replay("read_ios.log", emit_log, emit_progress)
