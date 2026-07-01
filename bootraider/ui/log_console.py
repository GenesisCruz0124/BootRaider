"""The dark, tagged, auto-scrolling log console."""
from __future__ import annotations

from html import escape

from PySide6.QtWidgets import QTextEdit

_LEVEL_COLORS = {
    "INFO": "#4fd7ff",
    "OK": "#3ddc84",
    "ERR": "#ff5c6c",
}


class LogConsole(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("logConsole")
        self.setReadOnly(True)

    def append_line(self, level: str, text: str) -> None:
        color = _LEVEL_COLORS.get(level, _LEVEL_COLORS["INFO"])
        tag = f'<span style="color:{color};">[ {level:>4} ]</span>'
        body = escape(text)
        self.append(f"{tag}&nbsp;&nbsp;{body}")
        self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def clear_log(self) -> None:
        self.clear()
