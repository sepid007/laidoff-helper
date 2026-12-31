from __future__ import annotations

from datetime import date, datetime, timezone

from backend.app import db

REUSE_TOPICS = ("what_it_does", "recent_news", "size", "layoffs", "people_known")
RESEARCH_SECTIONS = (
    "what_it_does",
    "recent_news",
    "size",
    "layoffs",
    "interview_reports",
    "recruiter",
    "people_known",
)
COMPANY_TOPICS = ("what_it_does", "recent_news", "size", "layoffs")
SORT_ORDER = {"research": 120, "people_known": 90}
REUSE_DAYS = 90
TOPIC_LABELS = {
    "what_it_does": "What it does",
    "recent_news": "Recent news",
    "size": "Size",
    "layoffs": "Layoffs",
    "interview_reports": "Interview reports",
    "recruiter": "Recruiter",
    "people_known": "People you know",
}


def item_topic(item: dict) -> str | None:
    if item.get("kind") == "people_known":
        return "people_known"
    if item.get("kind") == "research":
        topic = (item.get("payload") or {}).get("topic")
        return topic if isinstance(topic, str) else None
    return None


def research_section(item: dict) -> str | None:
    kind = item.get("kind")
    if kind == "research":
        topic = (item.get("payload") or {}).get("topic")
        return topic if topic in COMPANY_TOPICS else None
    if kind in {"interview_reports", "recruiter", "people_known"}:
        return kind
    return None


def closed_research_sections(application_id: str) -> dict[str, str]:
    """Return this job's approved or discarded research sections, including Nothing found."""
    closed: dict[str, str] = {}
    for item in db.list_agent_items(application_id, include_discarded=True):
        section = research_section(item)
        if section not in RESEARCH_SECTIONS:
            continue
        if (item.get("payload") or {}).get("state") in {"failed", "searching"}:
            continue
        state = item.get("state")
        if state not in {"approved", "discarded"}:
            continue
        current = closed.get(section)
        if current == "approved":
            continue
        closed[section] = state
    return closed


def skip_research_sections(application_id: str) -> set[str]:
    return set(covered_topics(application_id)) | set(closed_research_sections(application_id))


def finish_date(item: dict, run: dict | None) -> str | None:
    reused = (item.get("payload") or {}).get("reused_finished_on")
    if isinstance(reused, str) and reused.strip():
        return reused.strip()
    ended = (run or {}).get("ended_at")
    if not ended:
        return None
    parsed = datetime.fromisoformat(str(ended))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone().date().isoformat()


def within_window(finished_on: str | None, start_on: str) -> bool:
    if not finished_on:
        return False
    try:
        finished = date.fromisoformat(finished_on)
        started = date.fromisoformat(start_on)
    except ValueError:
        return False
    return 0 <= (started - finished).days <= REUSE_DAYS


def _applications_by_id() -> dict[str, dict]:
    return {application["id"]: application for application in db.list_applications()}


def _runs_by_id() -> dict[str, dict]:
    return {run["id"]: run for run in db.list_finished_research_runs()}


def _usable(item: dict, run: dict | None, start_on: str) -> bool:
    if item.get("state") not in {"approved", "waiting"}:
        return False
    if (item.get("payload") or {}).get("incomplete_reason"):
        return False
    if (item.get("payload") or {}).get("state") in {"failed", "searching"}:
        return False
    if not run or run.get("state") != "finished":
        return False
    return within_window(finish_date(item, run), start_on)


def _coverable(item: dict, run: dict | None, start_on: str) -> bool:
    if item.get("state") not in {"approved", "waiting"}:
        return False
    if (item.get("payload") or {}).get("incomplete_reason"):
        return False
    if (item.get("payload") or {}).get("state") in {"failed", "searching"}:
        return False
    return within_window(finish_date(item, run), start_on)


def discarded_topics(application_id: str) -> set[str]:
    topics: dict[str, set[str]] = {}
    for item in db.list_agent_items(application_id, include_discarded=True):
        topic = item_topic(item)
        if topic not in REUSE_TOPICS:
            continue
        topics.setdefault(topic, set()).add(item["state"])
    return {
        topic
        for topic, states in topics.items()
        if "discarded" in states and not states.intersection({"approved", "waiting"})
    }


def kept_items(application_id: str, start_on: str) -> dict[str, dict]:
    runs = {run["id"]: run for run in db.list_agent_runs(application_id)}
    kept: dict[str, dict] = {}
    for item in db.list_agent_items(application_id):
        topic = item_topic(item)
        if topic not in REUSE_TOPICS:
            continue
        if not (item.get("payload") or {}).get("reused_finished_on"):
            continue
        if not _coverable(item, runs.get(item["run_id"]), start_on):
            continue
        current = kept.get(topic)
        if current is None or (item.get("created_at") or "") >= (current.get("created_at") or ""):
            kept[topic] = item
    return kept


def drop_stale_reused(application_id: str, start_on: str) -> None:
    runs = {run["id"]: run for run in db.list_agent_runs(application_id)}
    for item in db.list_agent_items(application_id):
        if item_topic(item) not in REUSE_TOPICS:
            continue
        if not (item.get("payload") or {}).get("reused_finished_on"):
            continue
        if item["state"] not in {"approved", "waiting"}:
            continue
        if not within_window(finish_date(item, runs.get(item["run_id"])), start_on):
            db.delete_agent_item(item["id"])


def covered_topics(application_id: str, start_on: str | None = None) -> set[str]:
    return set(kept_items(application_id, start_on or db.local_today()))


def _newest_sources(application: dict, start_on: str, skip: set[str]) -> dict[str, tuple[dict, dict, str]]:
    key = db.company_key(application.get("company"))
    applications = _applications_by_id()
    runs = _runs_by_id()
    chosen: dict[str, tuple[dict, dict, str, tuple]] = {}
    for item in db.list_company_research_items():
        if item["application_id"] == application["id"]:
            continue
        source_app = applications.get(item["application_id"])
        if source_app is None or db.company_key(source_app.get("company")) != key:
            continue
        topic = item_topic(item)
        if topic not in REUSE_TOPICS or topic in skip:
            continue
        run = runs.get(item["run_id"])
        if not _usable(item, run, start_on):
            continue
        finished_on = finish_date(item, run) or ""
        rank = (finished_on, run.get("ended_at") or "", item.get("created_at") or "", item["id"])
        current = chosen.get(topic)
        if current is None or rank > current[3]:
            chosen[topic] = (item, source_app, finished_on, rank)
    return {topic: (item, source_app, finished_on) for topic, (item, source_app, finished_on, _rank) in chosen.items()}


def refresh_people(payload: dict, company: str) -> dict:
    key = db.company_key(company)
    saved = [person for person in db.list_people() if db.company_key(person.get("company")) == key]
    by_id = {person["id"]: person for person in saved}
    kept: list[dict] = []
    seen: set[str] = set()
    for person in payload.get("people") or []:
        person_id = person.get("person_id")
        if person_id not in by_id or person_id in seen:
            continue
        entry = {
            key_name: person.get(key_name)
            for key_name in ("person_id", "name", "company", "how_known", "statement", "supporting_text")
            if key_name in person
        }
        kept.append(entry)
        seen.add(person_id)
    for person in saved:
        if person["id"] in seen:
            continue
        company_name = person.get("company") or ""
        how_known = person.get("how_known")
        statement = f"{person['name']} is saved in People"
        if company_name:
            statement += f" for {company_name}"
        statement += "."
        kept.append(
            {
                "person_id": person["id"],
                "name": person["name"],
                "company": person.get("company"),
                "how_known": how_known,
                "statement": statement,
                "supporting_text": how_known or person["name"],
            }
        )
    refreshed = dict(payload)
    refreshed["people"] = kept
    refreshed["not_found"] = not kept
    return refreshed


def _copy_item(
    source: dict,
    application: dict,
    run: dict,
    source_application: dict,
    finished_on: str,
) -> dict:
    payload = dict(source.get("payload") or {})
    if item_topic(source) == "people_known":
        payload = refresh_people(payload, application.get("company") or "")
    payload["reused_from_application_id"] = source_application["id"]
    payload["reused_from_company"] = source_application.get("company") or ""
    payload["reused_from_position"] = source_application.get("position") or ""
    payload["reused_finished_on"] = finished_on
    return db.insert_agent_item(
        {
            "application_id": application["id"],
            "run_id": run["id"],
            "kind": source["kind"],
            "state": source["state"],
            "payload": payload,
            "text": source.get("text"),
            "resume_id": run.get("resume_id"),
            "resume_name": run.get("resume_name"),
            "sort_order": source.get("sort_order") or SORT_ORDER.get(source["kind"], 0),
            "created_at": db.utc_now(),
        }
    )


def _restore_item(source: dict, application: dict, run: dict) -> dict:
    payload = dict(source.get("payload") or {})
    if item_topic(source) == "people_known":
        payload = refresh_people(payload, application.get("company") or "")
    return db.insert_agent_item(
        {
            "application_id": application["id"],
            "run_id": run["id"],
            "kind": source["kind"],
            "state": source["state"],
            "payload": payload,
            "text": source.get("text"),
            "resume_id": run.get("resume_id"),
            "resume_name": run.get("resume_name"),
            "sort_order": source.get("sort_order") or SORT_ORDER.get(source["kind"], 0),
            "created_at": db.utc_now(),
        }
    )


def _log(run_id: str, topic: str, detail: str) -> None:
    db.add_agent_step(run_id, db.utc_now(), "reused", detail, topic)


def apply_reuse(application: dict, run: dict, start_on: str, snapshot: dict[str, dict]) -> set[str]:
    discarded = discarded_topics(application["id"])
    closed = set(closed_research_sections(application["id"]))
    covered: set[str] = set()
    for topic, item in snapshot.items():
        if topic in discarded:
            continue
        if item["state"] == "waiting":
            _restore_item(item, application, run)
        elif item_topic(item) == "people_known":
            refreshed = refresh_people(dict(item.get("payload") or {}), application.get("company") or "")
            db.update_agent_item(item["id"], payload=refreshed)
        covered.add(topic)
        finished_on = (item.get("payload") or {}).get("reused_finished_on") or finish_date(
            item, db.get_agent_run(item["run_id"])
        )
        _log(
            run["id"],
            topic,
            f"Kept {TOPIC_LABELS[topic]} already researched for this job. Researched {finished_on}.",
        )
    sources = _newest_sources(application, start_on, discarded | covered | closed)
    for topic, (item, source_application, finished_on) in sources.items():
        _copy_item(item, application, run, source_application, finished_on)
        covered.add(topic)
        _log(
            run["id"],
            topic,
            (
                f"Reused {TOPIC_LABELS[topic]} from {source_application.get('company')}, "
                f"{source_application.get('position')}. Researched {finished_on}."
            ),
        )
    return covered


def snapshot_kept(application: dict, start_on: str) -> dict[str, dict]:
    discarded = discarded_topics(application["id"])
    return {topic: item for topic, item in kept_items(application["id"], start_on).items() if topic not in discarded}
