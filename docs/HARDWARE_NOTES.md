# Hardware notes

BootRaider is honest about what needs extra hardware and what doesn't. This mirrors the reference UI pattern of graying out/labeling unfinished features ("(soon)") rather than faking a one-click action that doesn't really work that way.

## A8-A11 and T2 (checkm8) — software only

A normal USB cable and the [`gaster`](https://github.com/0x7ff/gaster) (or `palera1n`) binary on your PC is enough. No extra hardware required. `PWN DEVICE` calls this path directly when it detects a supported CPID.

## A12/A13 (and S4/S5) — external hardware required

Apple's SecureROM on A12/A13 closed the original checkm8 hole. In June 2026, the security research group **Paradigm Shift** publicly disclosed (via coordinated disclosure with Apple) a new SecureROM arbitrary-code-execution exploit for A12/A13 called **usbliter8** (`github.com/prdgmshift/usbliter8`):

- It requires an **RP2350-based microcontroller board** (Raspberry Pi Pico 2, Waveshare RP2350 USB-A/Zero, or Pimoroni TINY2350), flashed with the exploit firmware from that repo.
- The board is wired via GPIO into a Lightning/USB breakout cable that the target device plugs into while in DFU mode. Apple's SecureROM USB stack can't normally be reached by a plain PC — the board acts as a malicious USB host and fires the exploit chain in under two seconds as soon as the device connects.
- There is **no software-only path**. A regular Lightning-to-USB cable plugged into your PC cannot trigger this exploit no matter what software runs on the PC side.
- The only PC-side software involved is `usbliter8ctl`, a small `pyusb` CLI with exactly two commands (`boot`, `demote`) used *after* the board has already gained code execution in SecureROM — this is what BootRaider's `usbliter8_wrapper.py` drives.

When `PWN DEVICE` detects an A12/A13 chip, BootRaider tells you this directly in the log console instead of pretending a cable-only pwn is possible, and points you at the upstream repo to build the board yourself.

## Erase/restore and diagnostics boot

These use official, Apple-signed firmware (via `pymobiledevice3`'s restore module or `idevicerestore`) and standard recovery-mode boot-args. No bootrom exploit or extra hardware is involved — this is the same class of operation iTunes/Finder perform.
