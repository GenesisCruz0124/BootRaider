# BootRaider

BootRaider is a desktop GUI for jailbreak research and diagnostics on **iOS devices you personally own**. It doesn't implement any exploit itself — it's a control panel that wires together existing, publicly disclosed, open-source security research tools behind a single dark-themed interface with a live, tagged log console.

> **This tool is for personal, educational, and security-research use on devices you own or are explicitly authorized to test. It is not an activation-lock bypass, carrier-unlock, or stolen-device recovery tool, and must not be used as one.** Erasing or re-provisioning a device you do not own or have explicit authorization for is illegal in most jurisdictions.

## What it actually does

BootRaider is a GUI shell around real external tools — it does not contain any bootrom or kernel exploit code:

| Feature | Backing tool | Notes |
|---|---|---|
| Device detection / chip identification | [`pymobiledevice3`](https://github.com/doronz88/pymobiledevice3) | Pure-Python, talks to the device over USB in normal/Recovery/DFU mode |
| checkm8 pwn (A8–A11, T2) | [`gaster`](https://github.com/0x7ff/gaster) | External binary you install yourself; BootRaider shells out to it |
| A12/A13 SecureROM pwn | [`usbliter8`](https://github.com/prdgmshift/usbliter8) | **Requires external hardware** — an RP2350 microcontroller board wired into a Lightning/USB breakout cable. A normal cable + software cannot do this; see [`docs/HARDWARE_NOTES.md`](docs/HARDWARE_NOTES.md) |
| Erase / restore with official signed firmware | `pymobiledevice3` restore module (or optional [`idevicerestore`](https://github.com/libimobiledevice/idevicerestore)) | A standard factory restore — not a bypass |
| Firmware/IPSW lookup | [ipsw.me API](https://ipswdownloads.docs.apiary.io/) | Read-only metadata query |

RAMDISK support is stubbed out and disabled ("(soon)") — it isn't implemented yet.

## Requirements

- Python 3.10+
- A USB cable and, for A12/A13 pwn specifically, an RP2350-based board flashed per the [usbliter8 README](https://github.com/prdgmshift/usbliter8) (Raspberry Pi Pico 2, Waveshare RP2350, or Pimoroni TINY2350)
- Optional external binaries on your `PATH` if you want real hardware operations: `gaster`, `usbliter8ctl`, `idevicerestore`

## Install

```bash
pip install -r requirements.txt
pip install -e .
```

## Run

```bash
# No hardware needed — replays scripted log output so you can see the UI/flow
bootraider --simulate

# Talks to real connected hardware via the wrappers above
bootraider --real
```

## Development

```bash
pip install -e ".[dev]"
pytest
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module layout and [`docs/HARDWARE_NOTES.md`](docs/HARDWARE_NOTES.md) for what is and isn't possible without extra hardware.

## License

GPLv3 — see [`LICENSE`](LICENSE).
