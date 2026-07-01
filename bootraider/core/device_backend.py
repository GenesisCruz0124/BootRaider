"""Defines the backend interface the UI talks to. `RealBackend` drives
actual connected hardware via the wrappers; `MockBackend` replays canned
log output so the app is demoable with no device attached. The UI never
needs to know which one it's holding.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from bootraider.core.worker import EmitLog, EmitProgress


class DeviceBackend(ABC):
    @abstractmethod
    def connection_status(self) -> str:
        """A short human-readable status line, e.g. 'Not connected' or
        'Connected: iPhone11,8 (DFU)'."""

    @abstractmethod
    def pwn(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        ...

    @abstractmethod
    def erase(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        ...

    @abstractmethod
    def boot_diag(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        ...

    @abstractmethod
    def read_ios(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        ...


class HardwareRequiredError(RuntimeError):
    """Raised when an action needs external hardware BootRaider can't drive by itself."""
