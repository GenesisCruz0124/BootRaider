"""QApplication bootstrap."""
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from bootraider.core.device_backend import DeviceBackend
from bootraider.ui.main_window import MainWindow


def run(backend: DeviceBackend) -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    window = MainWindow(backend)
    window.show()
    return app.exec()
