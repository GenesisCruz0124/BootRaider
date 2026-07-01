"""Classifies raw text lines (from subprocess output or in-process logging)
into the BootRaider log console's INFO/OK/ERR levels, and pulls out a
progress percentage when a line reports one.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_TAG_RE = re.compile(r"^\s*\[\s*(INFO|OK|ERR|ERROR)\s*\]\s*(.*)$", re.IGNORECASE)
_PERCENT_RE = re.compile(r"(\d{1,3})\s*%")

_ERR_KEYWORDS = ("error", "fail", "failed", "exception", "denied", "refused", "timeout", "timed out")
_OK_KEYWORDS = ("ok", "done", "success", "ready", "downloaded", "complete", "completed", "finished")

LEVELS = ("INFO", "OK", "ERR")


@dataclass(frozen=True)
class ParsedLine:
    level: str
    text: str
    progress: int | None


def parse_line(raw: str) -> ParsedLine:
    raw = raw.rstrip("\n")

    tag_match = _TAG_RE.match(raw)
    if tag_match:
        level = tag_match.group(1).upper()
        level = "ERR" if level == "ERROR" else level
        text = tag_match.group(2)
    else:
        level = _classify(raw)
        text = raw

    progress = _extract_progress(raw)
    return ParsedLine(level=level, text=text, progress=progress)


def _classify(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in _ERR_KEYWORDS):
        return "ERR"
    if any(word in lowered for word in _OK_KEYWORDS):
        return "OK"
    return "INFO"


def _extract_progress(text: str) -> int | None:
    match = _PERCENT_RE.search(text)
    if not match:
        return None
    pct = int(match.group(1))
    return max(0, min(100, pct))
