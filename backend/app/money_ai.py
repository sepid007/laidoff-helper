from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable

Completer = Callable[[str, str], str]

_completer: Completer | None = None

DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
AMOUNT_RE = re.compile(r"\$?\d{1,3}(?:,\d{3})+(?:\.\d{2})?|\$\d+(?:\.\d{2})?|\b\d+\.\d{2}\b|\b\d+\b")
ACCOUNT_LABEL_RE = re.compile(
    r"(?i)\b(?:account(?:\s+number)?|acct\.?)\s*[:#]?\s*([0-9][0-9\-]{4,}[0-9])"
)
DIGIT_RUN_RE = re.compile(r"\b\d(?:[\d\-]*\d){5,}\b|\b\d{2,4}(?:[ \-]\d{2,4}){2,}\b")


class MoneyHelpUnavailable(RuntimeError):
    pass


def set_completer(completer: Completer | None) -> None:
    global _completer
    _completer = completer


def hide_account_numbers(text: str) -> str:
    hidden = ACCOUNT_LABEL_RE.sub(lambda match: match.group(0).replace(match.group(1), "[hidden]"), text)

    def replace_run(match: re.Match[str]) -> str:
        value = match.group(0)
        digits = re.sub(r"\D", "", value)
        if len(digits) < 6:
            return value
        start = match.start()
        prefix = hidden[max(0, start - 1) : start]
        if prefix == "$" or "." in value:
            return value
        if DATE_RE.fullmatch(value.strip()):
            return value
        return "[hidden]"

    return DIGIT_RUN_RE.sub(replace_run, hidden)


def writing_configured() -> bool:
    return _completer is not None or bool(os.environ.get("OPENAI_API_KEY", "").strip())


def complete(system: str, user: str, timeout: float = 30) -> str:
    if _completer is not None:
        return _completer(system, user)
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise MoneyHelpUnavailable("Writing help is not set up. Add OPENAI_API_KEY to .env and restart Dorood.")
    payload = json.dumps(
        {
            "model": "gpt-6-luna",
            "reasoning_effort": "none",
            "store": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
    ).encode()
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=max(1.0, timeout)) as response:
            body = json.loads(response.read().decode())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError("Writing help failed") from exc
    try:
        return body["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("Writing help failed") from exc


def _normalize_amount(value: str) -> str:
    return value.replace("$", "").replace(",", "")


def added_facts(reply: str, allowed: str) -> bool:
    allowed_dates = set(DATE_RE.findall(allowed))
    allowed_amounts = {_normalize_amount(item) for item in AMOUNT_RE.findall(allowed)}
    for item in DATE_RE.findall(reply):
        if item not in allowed_dates:
            return True
    for item in AMOUNT_RE.findall(reply):
        if _normalize_amount(item) not in allowed_amounts:
            return True
    return False
