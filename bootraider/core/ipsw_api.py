"""Thin client for the read-only ipsw.me firmware-lookup API.

https://ipswdownloads.docs.apiary.io/ - no authentication required.
"""
from __future__ import annotations

from dataclasses import dataclass

import requests

BASE_URL = "https://api.ipsw.me/v4"
TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class FirmwareBuild:
    version: str
    buildid: str
    signed: bool
    url: str


def get_device_firmwares(identifier: str) -> list[FirmwareBuild]:
    """Fetch known firmware builds for a device identifier, e.g. 'iPhone11,8'."""
    resp = requests.get(f"{BASE_URL}/device/{identifier}", timeout=TIMEOUT_SECONDS)
    resp.raise_for_status()
    data = resp.json()
    firmwares = data.get("firmwares", [])
    return [
        FirmwareBuild(
            version=fw["version"],
            buildid=fw["buildid"],
            signed=bool(fw.get("signed", False)),
            url=fw["url"],
        )
        for fw in firmwares
    ]


def get_latest_signed(identifier: str) -> FirmwareBuild | None:
    signed = [fw for fw in get_device_firmwares(identifier) if fw.signed]
    if not signed:
        return None
    return signed[0]
