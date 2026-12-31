from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from urllib.parse import urldefrag

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from backend.app import agent_text, db, jobs_agent, search_guard

TOPICS = (
    "what_it_does",
    "recent_news",
    "size",
    "layoffs",
    "interview_report",
    "recruiter",
    "person_you_know",
)
RESEARCH_TOPICS = ("what_it_does", "recent_news", "size", "layoffs")
MAX_FINDINGS = 10
MAX_QUESTIONS = 3
PAGE_CHARS = 6000
SNIPPET_CHARS = 300
BLOCKED_QUESTION = re.compile(
    r"(?i)\b(?:password|passcode|sign-?in code|verification code|one-time code|2fa|pin|"
    r"ssn|social security|passport|driver'?s license|government id|bank account|"
    r"routing number|card number|cvv)\b"
)
EMAIL_RE = re.compile(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", re.I)


class ToolRefused(Exception):
    pass


def _norm(text: str | None) -> str:
    return re.sub(r"\s+", " ", text or "").strip().casefold()


def _canon(url: str) -> str:
    return urldefrag((url or "").strip())[0]


@dataclass
class AgentContext:
    runner: jobs_agent.Runner
    application: dict
    resume: str
    profile: dict
    run: dict
    actions: int = 0
    refused_streak: int = 0
    sources: dict = field(default_factory=dict)
    findings: list = field(default_factory=list)
    people_seen: set = field(default_factory=set)
    questions_saved: int = 0
    finish_reason: str | None = None
    finished: bool = False
    stop: jobs_agent.StopRun | None = None
    failure: str | None = None
    saved_topics: set = field(default_factory=set)
    mask_people: set = field(default_factory=set)

    @property
    def company(self) -> str:
        return self.application["company"]

    @property
    def position(self) -> str:
        return self.application["position"]


class SearchArgs(BaseModel):
    query: str = Field(min_length=1, max_length=200)
    kind: str = "web"
    reason: str = ""


class PageArgs(BaseModel):
    url: str
    reason: str = ""


class PeopleArgs(BaseModel):
    query: str = Field(min_length=1, max_length=100)
    reason: str = ""


class ReasonArgs(BaseModel):
    reason: str = ""


class FindingArgs(BaseModel):
    topic: str
    statement: str = Field(min_length=1, max_length=500)
    source: str
    supporting_text: str = Field(min_length=20, max_length=1000)
    role_match: str | None = None
    name: str | None = None
    title: str | None = None
    reason: str = ""


class QuestionArgs(BaseModel):
    question: str = Field(min_length=1, max_length=300)
    reason: str = ""


def _private_bits(profile: dict) -> list[str]:
    bits: list[str] = []
    name = (profile.get("name") or "").strip()
    if name:
        bits.append(name)
        parts = [part for part in name.split() if len(part) >= 3]
        bits.extend(parts)
    email = (profile.get("email") or "").strip()
    if email:
        bits.append(email)
    phone = re.sub(r"\D", "", profile.get("contact_information") or profile.get("phone") or "")
    if len(phone) >= 7:
        bits.append(phone)
    for line in (profile.get("contact_information") or "").splitlines():
        if len(line.strip()) >= 6 and "@" not in line:
            bits.append(line.strip())
    return [bit for bit in bits if bit]


def _contains_private(text: str, profile: dict) -> bool:
    hay = text.casefold()
    digits = re.sub(r"\D", "", text)
    for bit in _private_bits(profile):
        if bit.isdigit():
            if bit in digits:
                return True
        elif bit.casefold() in hay:
            return True
    return False


def _remember(ctx: AgentContext, url: str, **fields: object) -> None:
    key = _canon(url)
    current = ctx.sources.get(key, {})
    current.update(fields)
    current["url"] = url
    ctx.sources[key] = current


def _source(ctx: AgentContext, url: str) -> dict | None:
    return ctx.sources.get(_canon(url))


def _allowed_link(ctx: AgentContext, url: str) -> bool:
    key = _canon(url)
    if key in ctx.sources:
        return True
    own = ctx.application.get("link") or ""
    return bool(own) and _canon(own) == key


def _covered_query(ctx: AgentContext, query: str) -> str | None:
    from backend.app import jobs_cash_in

    covered = jobs_cash_in.skip_research_sections(ctx.application["id"])
    company = ctx.company
    planned = {
        "what_it_does": [f"{company} company overview"],
        "size": [f"{company} number of employees"],
        "recent_news": [company],
        "layoffs": [f"{company} layoffs"],
        "interview_reports": [
            f"{company} {ctx.position} interview experience",
            f"{company} interview experience",
        ],
        "recruiter": [
            f"site:linkedin.com/in {company} recruiter",
            f"{company} talent acquisition recruiter",
        ],
    }
    needle = " ".join(query.split()).casefold()
    for topic, planned_queries in planned.items():
        if topic in covered and needle in {item.casefold() for item in planned_queries}:
            return topic
    return None


def search_web(ctx: AgentContext, query: str, kind: str = "web", reason: str = "") -> str:
    if kind not in {"web", "news"}:
        raise ToolRefused("kind must be web or news.")
    if _covered_query(ctx, query):
        raise ToolRefused("That company topic was already researched.")
    blocked, _redacted = search_guard.inspect_query(query, ctx.profile, ctx.resume, ctx.application)
    if blocked or _contains_private(query, ctx.profile):
        raise ToolRefused("The search words include personal details.")
    try:
        results = ctx.runner.search(query, kind, "agent")
    except jobs_agent.ToolLimit as exc:
        raise ToolRefused(str(exc)) from exc
    except jobs_agent.StopRun as exc:
        ctx.stop = exc
        raise ToolRefused(exc.reason) from exc
    lines = []
    for result in results[:10]:
        _remember(
            ctx,
            result.url,
            text=f"{result.title}\n{result.description}",
            title=result.title,
            date=result.published,
            from_search_result=True,
            page_skipped=False,
            opened=False,
        )
        snippet = (result.description or "")[:SNIPPET_CHARS]
        lines.append(f"{result.title}\n{result.url}\n{result.published or 'no date'}\n{snippet}")
    return f"{len(results)} results\n" + "\n\n".join(lines)


def open_page(ctx: AgentContext, url: str, reason: str = "") -> str:
    if jobs_agent.is_linkedin_url(url):
        raise ToolRefused("LinkedIn pages are not opened. Use the public search result.")
    if not _allowed_link(ctx, url):
        raise ToolRefused("This link did not come from a search in this run.")
    try:
        page = ctx.runner.read(url, "agent")
    except jobs_agent.ToolLimit as exc:
        raise ToolRefused(str(exc)) from exc
    except jobs_agent.StopRun as exc:
        ctx.stop = exc
        raise ToolRefused(exc.reason) from exc
    if page is None:
        existing = _source(ctx, url) or {}
        reason = ctx.runner.last_skip or "the page could not be read"
        _remember(ctx, url, page_skipped=True, text=existing.get("text") or "")
        return f"skipped: {reason}"
    _remember(
        ctx,
        url,
        text=page.text,
        title=page.title,
        date=page.published or (_source(ctx, url) or {}).get("date"),
        opened=True,
        page_skipped=False,
        from_search_result=False,
    )
    return f"{page.title or url}\n{page.published or 'no date'}\n{page.text[:PAGE_CHARS]}"


def search_my_people(ctx: AgentContext, query: str, reason: str = "") -> str:
    from backend.app import jobs_cash_in

    if "people_known" in jobs_cash_in.skip_research_sections(ctx.application["id"]):
        raise ToolRefused("People you know was already researched.")
    needle = query.casefold().strip()
    found = []
    for person in db.list_people():
        blob = " ".join(
            str(person.get(key) or "") for key in ("name", "company", "how_known")
        ).casefold()
        if needle and needle in blob:
            found.append(person)
        if len(found) >= 20:
            break
    lines = []
    for person in found:
        ctx.people_seen.add(person["id"])
        if person.get("name"):
            ctx.mask_people.add(person["name"])
            from backend.app import agent_tracing

            agent_tracing.mask_person(person["name"])
        lines.append(
            f"{person['id']} | {person.get('name') or ''} | {person.get('company') or ''} | {person.get('how_known') or ''}"
        )
    return f"{len(found)} people\n" + "\n".join(lines)


def read_job_posting(ctx: AgentContext, reason: str = "") -> str:
    from backend.app import posting_safety

    app = ctx.application
    return "\n".join(
        [
            f"Company: {app.get('company') or ''}",
            f"Position: {app.get('position') or ''}",
            f"Address: {app.get('company_address') or ''}",
            f"Type of work: {app.get('type_of_work') or ''}",
            f"Link: {app.get('link') or ''}",
            posting_safety.cleaned_copy(app.get("description") or ""),
        ]
    )


def read_resume(ctx: AgentContext, reason: str = "") -> str:
    return ctx.resume


def _reject(reason: str) -> str:
    raise ToolRefused(reason)


def record_finding(
    ctx: AgentContext,
    topic: str,
    statement: str,
    source: str,
    supporting_text: str,
    role_match: str | None = None,
    name: str | None = None,
    title: str | None = None,
    reason: str = "",
) -> str:
    if topic not in TOPICS:
        _reject("That topic is not allowed.")
    from backend.app import jobs_cash_in

    covered = jobs_cash_in.skip_research_sections(ctx.application["id"])
    mapped = {"interview_report": "interview_reports", "person_you_know": "people_known"}.get(topic, topic)
    if topic in covered or mapped in covered:
        _reject("That topic was already researched.")
    if sum(1 for item in ctx.findings if item["topic"] == topic) >= MAX_FINDINGS:
        _reject("This topic already has 10 findings.")
    if any(
        item["topic"] == topic
        and item["source"] == source
        and item["statement"].casefold() == statement.casefold()
        for item in ctx.findings
    ):
        _reject("That finding is already recorded.")
    if topic == "person_you_know":
        if source not in ctx.people_seen:
            _reject("That person was not returned by a People search in this run.")
        person = db.get_person(source)
        if person is None:
            _reject("That person is not in People.")
        allowed = " ".join(str(person.get(key) or "") for key in ("name", "company", "how_known"))
        if _norm(supporting_text) not in _norm(allowed):
            _reject("The supporting text is not in that person's name, company, or how known.")
        ctx.findings.append(
            {
                "topic": topic,
                "statement": statement,
                "source": source,
                "supporting_text": supporting_text,
                "name": person.get("name"),
                "company": person.get("company"),
                "how_known": person.get("how_known"),
                "person_id": person["id"],
            }
        )
        return "Kept"
    seen = _source(ctx, source)
    if seen is None:
        _reject("That source link was not seen in this run.")
    text = seen.get("text") or ""
    if _norm(supporting_text) not in _norm(text):
        _reject("The supporting text is not on the page.")
    if agent_text.added_numbers(statement, supporting_text):
        _reject("The statement adds a number that is not in the supporting text.")
    if ctx.company.casefold() not in text.casefold():
        _reject("The source does not mention the company.")
    source_date = seen.get("date")
    if topic in {"recent_news", "layoffs"}:
        if not source_date:
            _reject("Recent news and layoffs need a dated source.")
        cutoff = (date.fromisoformat(db.local_today()) - timedelta(days=jobs_agent.RECENT_DAYS)).isoformat()
        if source_date < cutoff:
            _reject("That source is older than 12 months.")
    if topic == "recruiter":
        clean_name = str(agent_text.strip_emails(name or ""))
        clean_title = str(agent_text.strip_emails(title or ""))
        if not clean_name or not clean_title:
            _reject("A recruiter finding needs a name and title.")
        if EMAIL_RE.search(f"{name} {title} {statement}"):
            _reject("A recruiter finding cannot include an email address.")
        if _norm(clean_name) not in _norm(text) or _norm(clean_title) not in _norm(text):
            _reject("The name or title is not in the source.")
        if not jobs_agent.RECRUITER_TITLE_RE.search(clean_title):
            _reject("That title is not a recruiting role.")
        if not (seen.get("from_search_result") or seen.get("opened")):
            _reject("A recruiter finding needs a public search result.")
        name, title = clean_name, clean_title
    if topic == "interview_report" and role_match not in {"this_role", "other_role"}:
        _reject("role_match must be this_role or other_role.")
    ctx.findings.append(
        {
            "topic": topic,
            "statement": statement,
            "source": source,
            "supporting_text": supporting_text,
            "date": source_date,
            "date_kind": "published" if source_date else ("not_shown" if topic == "interview_report" else "read"),
            "role_match": role_match,
            "name": name,
            "title": title,
            "source_title": seen.get("title") or source,
            "from_search_result": bool(seen.get("from_search_result") and not seen.get("opened")),
        }
    )
    if topic == "recruiter" and seen.get("from_search_result") and not seen.get("opened"):
        ctx.runner.log(
            "search_result_used",
            "Used the name and title shown in search results; the page was not opened",
            "recruiter",
            source,
        )
    return "Kept"


def ask_user(ctx: AgentContext, question: str, reason: str = "") -> str:
    if ctx.questions_saved >= MAX_QUESTIONS:
        raise ToolRefused("This run already asked 3 questions.")
    if BLOCKED_QUESTION.search(question):
        raise ToolRefused("That question asks for private information.")
    db.insert_agent_question(
        {
            "application_id": ctx.application["id"],
            "run_id": ctx.run["id"],
            "question": question.strip(),
            "reason": reason or None,
        }
    )
    ctx.questions_saved += 1
    return "Saved for the user. The answer will come in a later run."


def finish(ctx: AgentContext, reason: str = "") -> str:
    ctx.finished = True
    ctx.finish_reason = reason or "No reason given"
    return "Finished"


def _wrap(ctx: AgentContext, name: str, fn: Callable, describe: Callable) -> Callable:
    def run(**kwargs: object) -> str:
        reason = str(kwargs.get("reason") or "")
        ctx.actions += 1
        ctx.runner.actions = ctx.actions
        ctx.runner.profile = ctx.profile
        ctx.runner.resume = ctx.resume
        ctx.runner.application = ctx.application
        try:
            result = fn(ctx, **kwargs)
        except ToolRefused as exc:
            outcome = "rejected" if name == "record_finding" else "refused"
            if outcome == "refused":
                ctx.refused_streak += 1
            else:
                ctx.refused_streak = 0
            label = "Rejected" if outcome == "rejected" else "Refused"
            logged = describe(kwargs)
            if name == "search_web":
                query = str(kwargs.get("query") or "")
                _blocked, redacted = search_guard.inspect_query(query, ctx.profile, ctx.resume, ctx.application)
                logged = f"{redacted} ({kwargs.get('kind')})"
            ctx.runner.log_action(name, logged, reason, outcome, f"{label}: {exc}")
            return f"REFUSED: {exc}"
        ctx.refused_streak = 0
        ctx.runner.log_action(name, describe(kwargs), reason, "ran", _summary(name, result))
        return result

    run.__name__ = name
    return run


def _summary(name: str, result: str) -> str:
    first = (result or "").splitlines()[0] if result else ""
    if name == "search_web":
        return first or "0 results"
    if name == "open_page":
        if result.startswith("skipped:"):
            return "Skipped: " + result.split(":", 1)[1].strip()
        return "Page read"
    if name == "search_my_people":
        return first or "0 people"
    if name in {"read_job_posting", "read_resume"}:
        return "Read"
    if name == "record_finding":
        return "Kept"
    if name == "ask_user":
        return "Saved for you"
    if name == "finish":
        return "Finished"
    return first[:180]


def _input_text(kwargs: dict) -> str:
    if "query" in kwargs and "kind" in kwargs:
        return f"{kwargs.get('query')} ({kwargs.get('kind')})"
    if "query" in kwargs:
        return str(kwargs.get("query") or "")
    if "url" in kwargs:
        return str(kwargs.get("url") or "")
    if "topic" in kwargs:
        return f"{kwargs.get('topic')}: {kwargs.get('statement') or ''}"
    if "question" in kwargs:
        return str(kwargs.get("question") or "")
    return ""


def make_tools(ctx: AgentContext) -> list[StructuredTool]:
    specs = [
        ("search_web", search_web, SearchArgs, "Search the web. kind is web or news."),
        ("open_page", open_page, PageArgs, "Open a link returned by a search in this run."),
        ("search_my_people", search_my_people, PeopleArgs, "Search the user's People by name, company, or how known."),
        ("read_job_posting", read_job_posting, ReasonArgs, "Read the saved job posting."),
        ("read_resume", read_resume, ReasonArgs, "Read the resume with contact details removed."),
        ("record_finding", record_finding, FindingArgs, "Record one finding with its source and supporting text."),
        ("ask_user", ask_user, QuestionArgs, "Save a question for the user. The run does not wait."),
        ("finish", finish, ReasonArgs, "Stop because the research is done. Give a reason."),
    ]
    tools = []
    for name, fn, schema, description in specs:
        tools.append(
            StructuredTool.from_function(
                func=_wrap(ctx, name, fn, _input_text),
                name=name,
                description=description,
                args_schema=schema,
            )
        )
    return tools
