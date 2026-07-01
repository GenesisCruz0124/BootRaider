"""Runs a long-lived backend action on a background QThread and streams
log/progress updates back to the UI thread via Qt signals, so the GUI
never blocks on subprocess I/O or network calls.
"""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QObject, QThread, Signal

# Signature every backend action must implement.
EmitLog = Callable[[str, str], None]       # (level, text) -> None
EmitProgress = Callable[[int], None]        # (percent) -> None
ActionFn = Callable[[EmitLog, EmitProgress], None]


class WorkerSignals(QObject):
    log_line = Signal(str, str)   # level, text
    progress = Signal(int)        # 0-100
    finished = Signal()
    failed = Signal(str)


class ActionWorker(QThread):
    """Runs `action` in a background thread, forwarding its emitted
    log/progress calls to Qt signals other objects can connect to."""

    def __init__(self, action: ActionFn, parent: QObject | None = None):
        super().__init__(parent)
        self._action = action
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            self._action(self._emit_log, self._emit_progress)
        except Exception as exc:  # noqa: BLE001 - surface any backend failure to the UI
            self.signals.log_line.emit("ERR", str(exc))
            self.signals.failed.emit(str(exc))
            return
        self.signals.finished.emit()

    def _emit_log(self, level: str, text: str) -> None:
        self.signals.log_line.emit(level, text)

    def _emit_progress(self, percent: int) -> None:
        self.signals.progress.emit(percent)
