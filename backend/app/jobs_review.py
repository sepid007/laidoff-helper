"""Checks for draft review: supported facts, copied wording, and user-edit warnings."""

from __future__ import annotations

import re

from backend.app import agent_text

WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9+.#/-]*")
CAP_RE = re.compile(r"\b[A-Z][A-Za-z0-9+.#/-]{1,}\b")
USER_CLAIM_RE = re.compile(r"\b(I|I'm|I've|I'd|my|me|myself)\b", re.I)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
SKILL_LINE_RE = re.compile(r"(?i)^\s*(?:[-*•]|\d+[.)])\s+")
LIST_SPLIT_RE = re.compile(r"\s*[,;/|]\s*")
ORDINARY_RE = re.compile(
    r"(?i)\b(you will|you'll|we are|we're|is hiring|looking for|responsible for|the role|this role)\b"
)
COMMON_WORDS = {
    "the",
    "a",
    "an",
    "this",
    "that",
    "these",
    "those",
    "and",
    "or",
    "but",
    "for",
    "with",
    "from",
    "dear",
    "sincerely",
    "hi",
    "hello",
    "thanks",
    "thank",
    "would",
    "could",
    "should",
    "will",
    "can",
    "may",
    "might",
    "please",
    "also",
    "after",
    "before",
    "because",
    "while",
    "about",
    "into",
    "over",
    "under",
    "than",
    "then",
    "them",
    "they",
    "their",
    "there",
    "what",
    "when",
    "where",
    "which",
    "who",
    "whom",
    "whose",
    "why",
    "how",
    "yes",
    "not",
    "all",
    "any",
    "each",
    "every",
    "both",
    "few",
    "more",
    "most",
    "other",
    "some",
    "such",
    "only",
    "own",
    "same",
    "too",
    "very",
    "just",
    "well",
    "back",
    "even",
    "still",
    "here",
    "once",
    "during",
    "without",
    "within",
}

NOT_REVIEWED = "This draft was not reviewed."
REVISION_FAILED = "The revision did not finish."
NOTHING_TO_CHANGE = "The reviewer found nothing to change."


def review_sources(resume: str, posting: str, approved_research: str) -> dict[str, str]:
    """Sources a review may use. Waiting research is never included by the caller."""
    return {
        "resume": resume or "",
        "posting": posting or "",
        "approved_research": approved_research or "",
    }


def empty_review(first_draft: str) -> dict:
    return {
        "status": "finished",
        "message": "",
        "first_draft": first_draft,
        "rejected_edits": [],
        "changes": [],
        "copied_stretches": [],
        "new_fact_warnings": [],
    }


def _norm(text: str) -> str:
    return agent_text.normalize(text)


def _contains(haystack: str, needle: str) -> bool:
    wanted = _norm(needle).strip(" .,;:")
    return bool(wanted) and wanted in _norm(haystack)


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_RE.split(text or "") if part.strip()]


def _skill_tokens(text: str) -> set[str]:
    tokens: set[str] = set()
    for line in (text or "").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        body = stripped
        if ":" in stripped and re.match(r"(?i)^(skills|requirements|required skills|technologies)\b", stripped):
            body = stripped.split(":", 1)[1]
        elif not SKILL_LINE_RE.match(stripped) and stripped.count(",") < 2:
            continue
        for piece in LIST_SPLIT_RE.split(SKILL_LINE_RE.sub("", body)):
            token = piece.strip(" .")
            if token and len(token.split()) <= 4:
                tokens.add(_norm(token))
    return tokens


def _fact_terms(text: str, vocabulary: set[str]) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for match in CAP_RE.findall(text or ""):
        key = _norm(match)
        if key in COMMON_WORDS:
            continue
        if key not in seen:
            seen.add(key)
            found.append(match)
    lowered = _norm(text)
    for token in sorted(vocabulary, key=len, reverse=True):
        if token and token in lowered and token not in seen:
            seen.add(token)
            found.append(token)
    return found


def _supported(
    term: str,
    sentence: str,
    resume: str,
    posting: str,
    research: str,
    company: str,
    position: str,
) -> bool:
    if _contains(resume, term):
        return True
    if company and _contains(company, term):
        return True
    if position and _contains(position, term):
        return True
    in_posting = _contains(posting, term)
    in_research = _contains(research, term)
    if not in_posting and not in_research:
        return False
    # A posting or research mention does not support a claim that the user has that fact.
    if USER_CLAIM_RE.search(sentence or ""):
        return False
    return True


def unsupported_facts(
    text: str,
    baseline: str,
    resume: str,
    posting: str,
    approved_research: str,
    company: str = "",
    position: str = "",
) -> list[str]:
    """Name facts in text that baseline does not already contain and the sources do not support."""
    allowed_numbers = "\n".join([resume or "", posting or "", approved_research or "", baseline or ""])
    facts: list[str] = []
    for item in agent_text.added_numbers(text or "", allowed_numbers):
        if item not in facts:
            facts.append(item)
    vocabulary = _skill_tokens(resume) | _skill_tokens(posting) | _skill_tokens(approved_research)
    baseline_norm = _norm(baseline)
    for sentence in _sentences(text):
        for term in _fact_terms(sentence, vocabulary):
            key = _norm(term)
            if not key or key in baseline_norm:
                continue
            if _supported(term, sentence, resume, posting, approved_research, company, position):
                continue
            if term not in facts and key not in {_norm(item) for item in facts}:
                facts.append(term)
    return facts


def reject_edit(
    edit: dict,
    first_draft: str,
    resume: str,
    posting: str,
    approved_research: str,
    company: str = "",
    position: str = "",
) -> str | None:
    """Return the unsupported fact added by this reviewer edit, or None if the edit may be used."""
    replace = str(edit.get("replace") or "")
    find = str(edit.get("find") or "")
    baseline = find if find else first_draft
    facts = unsupported_facts(replace, baseline, resume, posting, approved_research, company, position)
    return facts[0] if facts else None


def _words(text: str) -> list[str]:
    return [match.group(0).casefold() for match in WORD_RE.finditer(text or "")]


def _ignored_spans(posting: str, titles: list[str], names: list[str]) -> list[tuple[int, int]]:
    words = _words(posting)
    spans: list[tuple[int, int]] = []

    def mark_phrase(phrase: str) -> None:
        needle = _words(phrase)
        if not needle:
            return
        for index in range(0, len(words) - len(needle) + 1):
            if words[index : index + len(needle)] == needle:
                spans.append((index, index + len(needle)))

    for title in titles:
        mark_phrase(title)
    for name in names:
        mark_phrase(name)

    # Skill-list lines only. A skill named inside an ordinary sentence is not a list.
    cursor = 0
    for line in (posting or "").splitlines():
        line_words = _words(line)
        start = cursor
        end = cursor + len(line_words)
        cursor = end
        stripped = line.strip()
        if not stripped or not line_words:
            continue
        body = stripped
        labeled = bool(re.match(r"(?i)^(skills|requirements|required skills|technologies)\b", stripped))
        if labeled and ":" in stripped:
            body = stripped.split(":", 1)[1]
        items = [piece for piece in LIST_SPLIT_RE.split(SKILL_LINE_RE.sub("", body)) if piece.strip()]
        listed = labeled or bool(SKILL_LINE_RE.match(stripped)) or (
            len(items) >= 3 and all(len(item.split()) <= 4 for item in items) and not ORDINARY_RE.search(stripped)
        )
        if listed:
            spans.append((start, end))
    return spans


def _inside_ignored(start: int, end: int, spans: list[tuple[int, int]]) -> bool:
    return any(span_start <= start and end <= span_end for span_start, span_end in spans)


def copied_stretches(
    draft: str,
    posting: str,
    titles: list[str] | None = None,
    names: list[str] | None = None,
) -> list[str]:
    """Return copied stretches of 5 or more words that are not only a title, name, or skill list."""
    draft_words = _words(draft)
    posting_words = _words(posting)
    if len(draft_words) < 5 or len(posting_words) < 5:
        return []
    spans = _ignored_spans(posting, titles or [], names or [])
    found: list[str] = []
    seen: set[tuple[str, ...]] = set()
    index = 0
    while index <= len(draft_words) - 5:
        length = 5
        stretch = tuple(draft_words[index : index + length])
        if not _posting_has(posting_words, stretch):
            index += 1
            continue
        while index + length < len(draft_words) and _posting_has(
            posting_words, tuple(draft_words[index : index + length + 1])
        ):
            length += 1
        stretch = tuple(draft_words[index : index + length])
        if stretch not in seen and not _ignored_everywhere(posting_words, stretch, spans):
            seen.add(stretch)
            found.append(" ".join(stretch))
        index += length
    return found


def _posting_has(posting_words: list[str], stretch: tuple[str, ...]) -> bool:
    size = len(stretch)
    return any(tuple(posting_words[index : index + size]) == stretch for index in range(0, len(posting_words) - size + 1))


def _ignored_everywhere(posting_words: list[str], stretch: tuple[str, ...], spans: list[tuple[int, int]]) -> bool:
    size = len(stretch)
    hits = [
        index
        for index in range(0, len(posting_words) - size + 1)
        if tuple(posting_words[index : index + size]) == stretch
    ]
    if not hits:
        return False
    return all(_inside_ignored(index, index + size, spans) for index in hits)


def changes_made(first_draft: str, revised: str, allowed: list[dict]) -> list[dict]:
    """List only reviewer edits whose replacement is present in the revised draft."""
    if (revised or "") == (first_draft or ""):
        return []
    changes: list[dict] = []
    for edit in allowed:
        find = str(edit.get("find") or "")
        replace = str(edit.get("replace") or "")
        reason = str(edit.get("reason") or "").strip()
        if not replace or replace not in (revised or ""):
            continue
        if find and find in (revised or "") and find != replace:
            continue
        changes.append({"before": find or first_draft, "after": replace, "reason": reason})
    if not changes and revised != first_draft:
        reason = next((str(edit.get("reason") or "").strip() for edit in allowed if str(edit.get("reason") or "").strip()), "")
        changes.append({"before": first_draft, "after": revised, "reason": reason})
    return changes
