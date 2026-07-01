"""Backend that drives actual connected hardware."""
from __future__ import annotations

from bootraider.core import device_info
from bootraider.core.device_backend import DeviceBackend
from bootraider.core.worker import EmitLog, EmitProgress
from bootraider.wrappers import gaster_wrapper, pymobiledevice3_wrapper, usbliter8_wrapper


class RealBackend(DeviceBackend):
    def connection_status(self) -> str:
        device = pymobiledevice3_wrapper.detect_device()
        if device is None:
            return "Not connected"
        return f"Connected: {device.product_type} ({device.mode.upper()})"

    def pwn(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        device = pymobiledevice3_wrapper.detect_device()
        if device is None:
            emit_log("ERR", "No device detected. Put it in DFU mode and reconnect.")
            return
        if device.cpid is None:
            emit_log("ERR", "Device is not in DFU/Recovery mode; can't read its chip id.")
            return

        chip = device_info.lookup(device.cpid)
        if chip is None:
            emit_log("ERR", f"Unrecognized CPID {device.cpid}.")
            return

        emit_log("OK", f"Detected {device.product_type} ({chip.chip}, CPID {chip.cpid})")

        if chip.pwn_method == device_info.PwnMethod.CHECKM8:
            gaster_wrapper.pwn(emit_log, emit_progress)
        elif chip.pwn_method == device_info.PwnMethod.USBLITER8:
            emit_log("INFO", usbliter8_wrapper.HARDWARE_REQUIRED_MESSAGE)
        else:
            emit_log("ERR", f"No known bootrom exploit for {chip.chip}.")

    def erase(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        device = pymobiledevice3_wrapper.detect_device()
        if device is None:
            emit_log("ERR", "No device detected.")
            return
        from bootraider.core import ipsw_api

        emit_log("INFO", f"Looking up signed firmware for {device.product_type}...")
        firmware = ipsw_api.get_latest_signed(device.product_type)
        if firmware is None:
            emit_log("ERR", f"No signed firmware currently available for {device.product_type}.")
            return
        emit_log("OK", f"Found signed build {firmware.buildid} ({firmware.version})")
        pymobiledevice3_wrapper.restore_erase(firmware.url, emit_log, emit_progress)

    def boot_diag(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        emit_log("INFO", "Device booting into Diagnostics...")
        pymobiledevice3_wrapper.boot_diagnostics(emit_log, emit_progress)

    def read_ios(self, emit_log: EmitLog, emit_progress: EmitProgress) -> None:
        emit_log("INFO", "Reading lockdown info from connected device...")
        info = pymobiledevice3_wrapper.read_lockdown_info()
        product = info.get("ProductType", "unknown")
        version = info.get("ProductVersion", "unknown")
        build = info.get("BuildVersion", "unknown")
        emit_log("OK", f"Product: {product}")
        emit_log("OK", f"Current firmware: iOS {version} (build {build})")

        from bootraider.core import ipsw_api

        firmware = ipsw_api.get_latest_signed(product)
        if firmware is not None:
            emit_log("OK", f"Latest signed build: {firmware.buildid} ({firmware.version})")
        else:
            emit_log("INFO", "No signed firmware currently available for this device.")
