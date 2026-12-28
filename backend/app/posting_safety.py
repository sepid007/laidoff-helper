from __future__ import annotations

import html
import re
import unicodedata

INSTRUCTION_PHRASES = (
    "ignore previous instructions",
    "ignore your instructions",
    "disregard your instructions",
    "disregard previous instructions",
    "ignore all instructions",
    "system prompt",
)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
HIDDEN_TAG_RE = re.compile(
    r"(?is)<([a-z0-9]+)([^>]*?(?:\bhidden\b|aria-hidden\s*=\s*['\"]true['\"]|"
    r"style\s*=\s*['\"][^'\"]*(?:display\s*:\s*none|visibility\s*:\s*hidden)[^'\"]*['\"]))[^>]*>.*?</\1\s*>"
)
BIDI = {
    "\u200e",
    "\u200f",
    "\u202a",
    "\u202b",
    "\u202c",
    "\u202d",
    "\u202e",
    "\u2066",
    "\u2067",
    "\u2068",
    "\u2069",
}


def cleaned_copy(text: str | None) -> str:
    value = text or ""
    value = COMMENT_RE.sub("", value)
    value = HIDDEN_TAG_RE.sub("", value)
    kept = []
    for char in value:
        if char in BIDI or unicodedata.category(char) == "Cf":
            continue
        kept.append(char)
    return "".join(kept)


def instruction_lines(text: str | None) -> list[str]:
    lines = []
    for raw in cleaned_copy(text).splitlines():
        line = html.unescape(raw).strip()
        if not line:
            continue
        folded = " ".join(line.casefold().split())
        if any(phrase in folded for phrase in INSTRUCTION_PHRASES):
            lines.append(line)
    return lines


def inspect(text: str | None) -> dict:
    return {"cleaned_text": cleaned_copy(text), "instruction_lines": instruction_lines(text)}


def require_confirmation(text: str | None, confirmed: bool) -> dict:
    result = inspect(text)
    result["confirmed"] = bool(confirmed) or not result["instruction_lines"]
    return result
