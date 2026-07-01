"""BootRaider's main window: sidebar of action buttons + a live log console,
mirroring the layout pattern of dark-themed device-flashing tools (status
line up top, sidebar on the left, scrolling tagged log filling the rest).
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from bootraider.core.device_backend import DeviceBackend
from bootraider.core.worker import ActionWorker
from bootraider.ui.log_console import LogConsole

APP_TITLE = "BootRaider v0.1"
APP_SUBTITLE = "A personal jailbreak toolkit for A-series iDevices, built on open-source research"


class MainWindow(QMainWindow):
    def __init__(self, backend: DeviceBackend, parent=None):
        super().__init__(parent)
        self._backend = backend
        self._worker: ActionWorker | None = None

        self.setWindowTitle(APP_TITLE)
        self.resize(1000, 640)
        self._build_ui()
        self._load_theme()
        self._refresh_status()

    # -- UI construction -------------------------------------------------

    def _build_ui(self) -> None:
        central = QWidget(self)
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)

        title = QLabel(APP_TITLE, central)
        title.setObjectName("titleLabel")
        subtitle = QLabel(APP_SUBTITLE, central)
        subtitle.setObjectName("subtitleLabel")
        root.addWidget(title)
        root.addWidget(subtitle)

        self.status_label = QLabel("Not connected", central)
        self.status_label.setObjectName("statusLabel")
        root.addWidget(self.status_label)

        body = QHBoxLayout()
        root.addLayout(body, stretch=1)

        sidebar = QVBoxLayout()
        body.addLayout(sidebar)

        self.pwn_button = self._make_button("PWN DEVICE", self._on_pwn, primary=True)
        self.erase_button = self._make_button("ERASE DEVICE", self._on_erase)
        self.boot_diag_button = self._make_button("BOOT DIAG", self._on_boot_diag)
        self.ramdisk_button = self._make_button("RAMDISK (soon)", None)
        self.ramdisk_button.setEnabled(False)
        self.read_ios_button = self._make_button("Read iOS", self._on_read_ios)
        self.clear_log_button = self._make_button("Clear Log", self._on_clear_log)

        for button in (
            self.pwn_button,
            self.erase_button,
            self.boot_diag_button,
            self.ramdisk_button,
            self.read_ios_button,
            self.clear_log_button,
        ):
            sidebar.addWidget(button)
        sidebar.addStretch(1)

        right = QVBoxLayout()
        body.addLayout(right, stretch=1)

        self.log_console = LogConsole(central)
        right.addWidget(self.log_console, stretch=1)

        self.progress_bar = QProgressBar(central)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        right.addWidget(self.progress_bar)

    def _make_button(self, label: str, handler, primary: bool = False) -> QPushButton:
        button = QPushButton(label, self)
        if primary:
            button.setObjectName("primaryButton")
        if handler is not None:
            button.clicked.connect(handler)
        return button

    def _load_theme(self) -> None:
        qss_path = Path(__file__).with_name("theme.qss")
        self.setStyleSheet(qss_path.read_text())

    # -- Actions -----------------------------------------------------------

    def _on_pwn(self) -> None:
        self._run_action(self._backend.pwn)

    def _on_erase(self) -> None:
        self._run_action(self._backend.erase)

    def _on_boot_diag(self) -> None:
        self._run_action(self._backend.boot_diag)

    def _on_read_ios(self) -> None:
        self._run_action(self._backend.read_ios)

    def _on_clear_log(self) -> None:
        self.log_console.clear_log()
        self.progress_bar.setValue(0)

    def _action_buttons(self) -> list[QPushButton]:
        return [self.pwn_button, self.erase_button, self.boot_diag_button, self.read_ios_button]

    def _run_action(self, action) -> None:
        if self._worker is not None and self._worker.isRunning():
            return

        self.progress_bar.setValue(0)
        for button in self._action_buttons():
            button.setEnabled(False)

        self._worker = ActionWorker(action, self)
        self._worker.signals.log_line.connect(self.log_console.append_line)
        self._worker.signals.progress.connect(self.progress_bar.setValue)
        self._worker.signals.finished.connect(self._on_action_finished)
        self._worker.signals.failed.connect(self._on_action_finished)
        self._worker.start()

    def _on_action_finished(self, *_args) -> None:
        for button in self._action_buttons():
            button.setEnabled(True)
        self._refresh_status()

    def _refresh_status(self) -> None:
        self.status_label.setText(self._backend.connection_status())
