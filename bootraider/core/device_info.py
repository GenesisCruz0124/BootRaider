"""Chip identification and pwn-strategy lookup for connected iOS devices."""
from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from importlib import resources


class PwnMethod(str, Enum):
    CHECKM8 = "checkm8"          # A8-A11 + T2, software-only via gaster/palera1n
    USBLITER8 = "usbliter8"       # A12/A13/S4/S5, requires external RP2350 hardware
    UNSUPPORTED = "unsupported"   # no known bootrom exploit


_CHECKM8_CHIPS = {"A8", "A8X", "A9", "A9X", "A10", "A10X", "A11", "T2"}
_USBLITER8_CHIPS = {"A12", "A12X", "A12Z", "A13", "S4", "S5"}


@dataclass(frozen=True)
class ChipInfo:
    cpid: str
    chip: str
    family: str
    examples: list[str]
    pwn_method: PwnMethod


def _load_table() -> dict[str, dict]:
    raw = resources.files("bootraider.resources").joinpath("device_table.json").read_text()
    return json.loads(raw)


_TABLE = _load_table()


def lookup(cpid: int | str) -> ChipInfo | None:
    """Look up chip info from a CPID (int or '0x....' string)."""
    key = cpid if isinstance(cpid, str) else hex(cpid)
    key = key.lower()
    entry = _TABLE.get(key)
    if entry is None:
        return None
    chip = entry["chip"]
    if chip in _CHECKM8_CHIPS:
        method = PwnMethod.CHECKM8
    elif chip in _USBLITER8_CHIPS:
        method = PwnMethod.USBLITER8
    else:
        method = PwnMethod.UNSUPPORTED
    return ChipInfo(cpid=key, chip=chip, family=entry["family"], examples=entry["examples"], pwn_method=method)
