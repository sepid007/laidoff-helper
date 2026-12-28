from __future__ import annotations

import re

EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)
PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{6,}\d)")
WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9+.#/-]*")
EMPLOYER_RE = re.compile(
    r"\bat\s+([A-Z][A-Za-z0-9&.'-]*(?:\s+[A-Z][A-Za-z0-9&.'-]*){0,3})"
)
SCHOOL_RE = re.compile(
    r"\b((?:[A-Z][A-Za-z.'-]+\s+){0,4}(?:University|College|Institute|School)(?:\s+of\s+[A-Z][A-Za-z.'-]+)?)\b"
)
SKILL_LINE_RE = re.compile(r"(?im)^\s*skills?\s*:\s*(.+)$")
TITLE_RE = re.compile(
    r"(?im)^\s*([A-Z][A-Za-z0-9 /+-]{2,40}?)\s+at\s+[A-Z]"
)


def _words(text: str) -> list[str]:
    return [match.group(0).casefold() for match in WORD_RE.finditer(text or "")]


def _phrases_from_resume(resume: str) -> tuple[list[str], list[str]]:
    skills: list[str] = []
    for match in SKILL_LINE_RE.finditer(resume or ""):
        skills.extend(part.strip() for part in re.split(r"[,;/|]", match.group(1)) if part.strip())
    titles = [match.group(1).strip() for match in TITLE_RE.finditer(resume or "")]
    return skills, titles


def _employers(resume: str, profile: dict | None) -> list[str]:
    found = [match.group(1).strip(" .,") for match in EMPLOYER_RE.finditer(resume or "")]
    last = ((profile or {}).get("last_employer") or "").strip()
    if last:
        found.append(last)
    return found


def _schools(resume: str) -> list[str]:
    return [match.group(1).strip() for match in SCHOOL_RE.finditer(resume or "")]


def _allowed_words(resume: str, application: dict | None, profile: dict | None) -> set[str]:
    application = application or {}
    skills, titles = _phrases_from_resume(resume)
    allowed = set()
    for phrase in [
        application.get("company") or "",
        application.get("position") or "",
        *skills,
        *titles,
    ]:
        allowed.update(_words(phrase))
    return {word for word in allowed if word}


def _contact_bits(profile: dict | None, resume: str) -> list[str]:
    profile = profile or {}
    bits: list[str] = []
    name = (profile.get("name") or "").strip()
    if name:
        bits.append(name)
        bits.extend(part for part in name.split() if len(part) >= 3)
    email = (profile.get("email") or "").strip()
    if email:
        bits.append(email)
    for line in (profile.get("contact_information") or "").splitlines():
        if line.strip():
            bits.append(line.strip())
    bits.extend(EMAIL_RE.findall(resume or ""))
    bits.extend(PHONE_RE.findall(resume or ""))
    return [bit for bit in bits if bit]


def blocked_spans(
    query: str,
    profile: dict | None,
    resume: str,
    application: dict | None,
) -> list[str]:
    application = application or {}
    target = (application.get("company") or "").strip()
    spans: list[str] = []
    hay = query or ""

    def add(span: str) -> None:
        cleaned = span.strip()
        if cleaned and cleaned.casefold() not in {item.casefold() for item in spans}:
            spans.append(cleaned)

    for bit in _contact_bits(profile, resume):
        digits = re.sub(r"\D", "", bit)
        if len(digits) >= 7 and digits in re.sub(r"\D", "", hay):
            add(bit)
        elif bit.casefold() in hay.casefold():
            add(bit)

    for employer in _employers(resume, profile):
        if target and employer.casefold() == target.casefold():
            continue
        if employer.casefold() in hay.casefold():
            add(employer)

    for school in _schools(resume):
        if school.casefold() in hay.casefold():
            add(school)

    allowed = _allowed_words(resume, application, profile)
    resume_words = _words(resume)
    query_words = _words(hay)
    resume_grams = {tuple(resume_words[index : index + 5]) for index in range(max(0, len(resume_words) - 4))}
    for index in range(max(0, len(query_words) - 4)):
        gram = tuple(query_words[index : index + 5])
        if gram in resume_grams and not set(gram) <= allowed:
            add(" ".join(gram))
    return spans


def redact_query(query: str, spans: list[str]) -> str:
    redacted = query or ""
    for span in sorted(spans, key=len, reverse=True):
        redacted = re.sub(re.escape(span), "[removed]", redacted, flags=re.I)
        digits = re.sub(r"\D", "", span)
        if len(digits) >= 7:
            redacted = PHONE_RE.sub(
                lambda match: "[removed]" if re.sub(r"\D", "", match.group(0)) == digits else match.group(0),
                redacted,
            )
        words = span.split()
        if len(words) >= 5:
            pattern = r"\W+".join(re.escape(word) for word in words)
            redacted = re.sub(pattern, "[removed]", redacted, flags=re.I)
    return redacted


def inspect_query(
    query: str,
    profile: dict | None,
    resume: str,
    application: dict | None,
) -> tuple[bool, str]:
    spans = blocked_spans(query, profile, resume, application)
    if not spans:
        return False, query
    return True, redact_query(query, spans)
