from __future__ import annotations

import re

YOUR_NAME = "[Your name]"
YOUR_CONTACT = "[Your contact details]"
THEIR_NAME = "[Their name]"

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")
PROFILE_LINK_RE = re.compile(r"(?i)(?:https?://)?(?:www\.)?linkedin\.com/in/[\w%-]+/?")
STREET_LINE_RE = re.compile(
    r"(?im)^.*\b\d{1,6}\s+(?:[A-Za-z0-9.'-]+\s+){0,4}"
    r"(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|lane|ln|way|court|ct|place|pl|"
    r"parkway|pkwy|highway|hwy|terrace|circle|cir)\b\.?.*$"
)
CITY_ZIP_RE = re.compile(r"\b[A-Z][A-Za-z .'-]+,\s*[A-Z]{2}\s+\d{5}(?:-\d{4})?\b")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
MONEY_RE = re.compile(r"\$\d[\d,]*(?:\.\d+)?")
PERCENT_RE = re.compile(r"\b\d+(?:\.\d+)?%")
NUMBER_RE = re.compile(r"(?<![\w.-])\d[\d,]*(?:\.\d+)?(?![\w%])")


def contact_lines(profile: dict | None) -> list[str]:
    return _profile_values(profile)


def _profile_values(profile: dict | None) -> list[str]:
    if not profile:
        return []
    values = [profile.get("email") or ""]
    for line in (profile.get("contact_information") or "").splitlines():
        values.append(line)
    return [value.strip() for value in values if value and value.strip()]


def remove_contact_details(text: str, profile: dict | None) -> str:
    cleaned = text or ""
    for value in sorted(_profile_values(profile), key=len, reverse=True):
        cleaned = re.sub(re.escape(value), " ", cleaned, flags=re.IGNORECASE)
    cleaned = EMAIL_RE.sub(" ", cleaned)
    cleaned = PROFILE_LINK_RE.sub(" ", cleaned)
    cleaned = PHONE_RE.sub(" ", cleaned)
    cleaned = STREET_LINE_RE.sub("", cleaned)
    cleaned = CITY_ZIP_RE.sub(" ", cleaned)
    name = ((profile or {}).get("name") or "").strip()
    if name:
        cleaned = re.sub(re.escape(name), YOUR_NAME, cleaned, flags=re.IGNORECASE)
    lines = []
    for line in cleaned.splitlines():
        line = re.sub(r"[ \t]{2,}", " ", line)
        line = re.sub(r"^(?:\s*[|•·,;/-]\s*)+|(?:\s*[|•·,;/-]\s*)+$", "", line).strip()
        line = re.sub(r"(?:\s*\|\s*){2,}", " | ", line)
        lines.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def fill_placeholders(text: str | None, profile: dict | None, their_name: str | None = None) -> str:
    if text is None:
        return ""
    name = ((profile or {}).get("name") or "").strip()
    contact = "\n".join(_profile_values(profile))
    filled = text.replace(YOUR_NAME, name)
    if their_name:
        filled = filled.replace(THEIR_NAME, their_name)
    if contact:
        filled = filled.replace(YOUR_CONTACT, contact)
    else:
        filled = re.sub(r"\n?[ \t]*" + re.escape(YOUR_CONTACT) + r"[ \t]*", "", filled)
    return filled.strip()


def strip_emails(value: object) -> object:
    if isinstance(value, str):
        return re.sub(r"[ \t]{2,}", " ", EMAIL_RE.sub("", value)).strip()
    if isinstance(value, list):
        return [strip_emails(item) for item in value]
    if isinstance(value, dict):
        return {key: strip_emails(item) for key, item in value.items()}
    return value


def normalize(text: str) -> str:
    value = (text or "").casefold()
    value = value.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    value = value.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", value).strip()


def quote_in_resume(quote: str | None, resume_text: str) -> bool:
    wanted = normalize(quote or "").strip(" .,;:")
    if len(wanted) < 3:
        return False
    return wanted in normalize(resume_text)


def _number_key(value: str) -> str:
    return value.replace("$", "").replace(",", "").rstrip("%")


def added_numbers(reply: str, allowed: str) -> list[str]:
    reply = reply or ""
    allowed = allowed or ""
    added: list[str] = []
    allowed_lower = allowed.casefold()
    for email in EMAIL_RE.findall(reply):
        if email.casefold() not in allowed_lower:
            added.append(email)
    without_emails = EMAIL_RE.sub(" ", reply)
    allowed_dates = set(DATE_RE.findall(allowed))
    for item in DATE_RE.findall(without_emails):
        if item not in allowed_dates:
            added.append(item)
    without_dates = DATE_RE.sub(" ", without_emails)
    allowed_numbers = {_number_key(item) for item in MONEY_RE.findall(allowed)}
    allowed_numbers |= {_number_key(item) for item in PERCENT_RE.findall(allowed)}
    allowed_numbers |= {_number_key(item) for item in NUMBER_RE.findall(DATE_RE.sub(" ", allowed))}
    allowed_numbers |= {_number_key(item) for item in re.findall(r"\d+", allowed)}
    for pattern in (MONEY_RE, PERCENT_RE):
        for item in pattern.findall(without_dates):
            if _number_key(item) not in allowed_numbers:
                added.append(item)
        without_dates = pattern.sub(" ", without_dates)
    for item in NUMBER_RE.findall(without_dates):
        key = _number_key(item).rstrip(".")
        if key and key not in allowed_numbers:
            added.append(item.rstrip(".,"))
    return added
