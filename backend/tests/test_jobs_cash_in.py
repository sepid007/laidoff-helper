from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from backend.app import db, jobs_graph
from backend.tests.scripted_model import ScriptedChatModel
from backend.tests.test_jobs_agent import (  # noqa: F401
    JOB_TEXT,
    TODAY,
    add_app,
    agent,
    clock,
    draft,
    fixed_today,
    items_of,
    research,
    run_now,
    run_of,
    summary,
    upload_resume,
    web,
    writer,
)

COMPANY_SEARCHES = {
    "Northwind company overview",
    "Northwind number of employees",
    "Northwind",
    "Northwind layoffs",
}
ROLE_SEARCHES = {
    "Northwind Data Analyst interview experience",
    "Northwind interview experience",
    "site:linkedin.com/in Northwind recruiter",
    "Northwind talent acquisition recruiter",
}


@pytest.fixture(autouse=True)
def reset_model():
    jobs_graph.set_chat_model(None)
    yield
    jobs_graph.set_chat_model(None)


def ready(client: TestClient) -> None:
    upload_resume(client)


def fact(statement: str) -> dict:
    return {
        "statement": statement,
        "source_url": "https://northwind.example.com/about",
        "source_title": "About Northwind",
        "date": "2026-11-02",
        "date_kind": "published",
    }


def topic_payload(topic: str, statement: str | None, **extra: object) -> dict:
    facts = [fact(statement)] if statement else []
    payload = {"topic": topic, "facts": facts, "not_found": not facts, **extra}
    return payload


def seed_run(
    application_id: str,
    finished_on: str,
    items: list[dict],
    state: str = "finished",
) -> dict:
    run = db.create_agent_run(
        {
            "kind": "research",
            "application_id": application_id,
            "started_at": f"{finished_on}T17:00:00+00:00",
        }
    )
    db.update_agent_run(run["id"], state=state, ended_at=f"{finished_on}T18:00:00+00:00")
    saved = []
    for item in items:
        saved.append(
            db.insert_agent_item(
                {
                    "application_id": application_id,
                    "run_id": run["id"],
                    "kind": item["kind"],
                    "state": item.get("state", "waiting"),
                    "payload": item["payload"],
                    "sort_order": 90 if item["kind"] == "people_known" else 120,
                }
            )
        )
    return {"run": db.get_agent_run(run["id"]), "items": saved}


def company_items(
    *,
    what: str = "Northwind makes maps.",
    news: str | None = "Northwind launched a map.",
    size: str = "Northwind has 1,200 employees.",
    layoffs: str | None = None,
    people: list[dict] | None = None,
    states: dict[str, str] | None = None,
    incomplete: dict[str, str] | None = None,
) -> list[dict]:
    states = states or {}
    incomplete = incomplete or {}
    rows = []
    for topic, statement in (
        ("what_it_does", what),
        ("recent_news", news),
        ("size", size),
        ("layoffs", layoffs),
    ):
        extra = {}
        if topic in incomplete:
            extra["incomplete_reason"] = incomplete[topic]
        rows.append(
            {
                "kind": "research",
                "state": states.get(topic, "waiting"),
                "payload": topic_payload(topic, statement, **extra),
            }
        )
    rows.append(
        {
            "kind": "people_known",
            "state": states.get("people_known", "waiting"),
            "payload": {"people": people or [], "not_found": not people},
        }
    )
    return rows


def searched(web_fake) -> set[str]:
    return {query for query, _kind in web_fake.searches}


def topic_item(data: dict, topic: str) -> dict:
    if topic == "people_known":
        return items_of(data, "people_known")[0]
    return next(item for item in items_of(data, "research") if item["payload"]["topic"] == topic)


def later_job(client: TestClient, **fields: object) -> dict:
    return add_app(client, position="Data Analyst II", **fields)


def test_company_key_trims_spaces_and_case() -> None:
    assert db.company_key("  North   Wind ") == db.company_key("north wind")
    assert db.company_key("Northwind") != db.company_key("Northwind Analytics")
    assert db.normalize_key("  North   Wind ") != db.company_key("  North   Wind ")


def test_older_application_summary_still_loads(agent: TestClient) -> None:
    ready(agent)
    saved = add_app(agent)
    seed_run(saved["id"], "2026-12-20", company_items())
    data = summary(agent, saved["id"])
    assert topic_item(data, "what_it_does")["payload"]["facts"][0]["statement"] == "Northwind makes maps."
    assert "reused_from_company" not in topic_item(data, "what_it_does")["payload"]


def test_later_job_reuses_recent_company_research(agent: TestClient, web) -> None:
    ready(agent)
    person = agent.post(
        "/api/people",
        json={
            "name": "Casey Nguyen",
            "company": "Northwind",
            "how_known": "Former coworker",
            "email": "casey@example.com",
            "phone": "415-555-0199",
            "notes": "Do not copy",
        },
    ).json()
    first = add_app(agent)
    seed_run(
        first["id"],
        "2026-12-20",
        company_items(
            people=[
                {
                    "person_id": person["id"],
                    "name": "Casey Nguyen",
                    "company": "Northwind",
                    "how_known": "Former coworker",
                    "statement": "Casey worked with the mapping team.",
                    "supporting_text": "Former coworker",
                }
            ],
            states={"what_it_does": "approved", "layoffs": "waiting"},
        ),
    )
    second = later_job(agent)
    run = run_of(agent, research(agent, second["id"])["id"])
    data = summary(agent, second["id"])
    for topic, statement in (
        ("what_it_does", "Northwind makes maps."),
        ("recent_news", "Northwind launched a map."),
        ("size", "Northwind has 1,200 employees."),
    ):
        item = topic_item(data, topic)
        assert item["payload"]["facts"][0]["statement"] == statement
        assert item["payload"]["facts"][0]["source_url"] == "https://northwind.example.com/about"
        assert item["payload"]["reused_finished_on"] == "2026-12-20"
        assert item["id"] != topic_item(summary(agent, first["id"]), topic)["id"]
    assert topic_item(data, "layoffs")["payload"]["not_found"] is True
    assert topic_item(data, "what_it_does")["state"] == "approved"
    assert topic_item(data, "layoffs")["state"] == "waiting"
    people = topic_item(data, "people_known")["payload"]["people"]
    assert people[0]["name"] == "Casey Nguyen"
    assert "email" not in people[0] and "phone" not in people[0] and "notes" not in people[0]
    assert items_of(data, "recruiter")
    assert items_of(data, "interview_reports")
    assert data["fit"]["available"] is True
    assert items_of(data, "cover_letter") == []
    assert items_of(data, "comparison") == []
    queries = searched(web)
    assert COMPANY_SEARCHES.isdisjoint(queries)
    assert "Northwind Data Analyst II interview experience" in queries
    assert "Northwind interview experience" in queries
    assert "site:linkedin.com/in Northwind recruiter" in queries
    assert "Northwind talent acquisition recruiter" in queries
    assert run["searches_used"] == len(web.searches)
    log = " ".join(step["detail"] for step in run["steps"])
    assert "Reused What it does from Northwind, Data Analyst. Researched 2026-12-20." in log
    assert "Northwind company overview" not in log
    source = summary(agent, first["id"])
    assert topic_item(source, "what_it_does")["state"] == "approved"
    assert topic_item(source, "what_it_does")["payload"]["facts"][0]["statement"] == "Northwind makes maps."


def test_not_found_topic_is_reused(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], (TODAY - timedelta(days=90)).isoformat(), company_items(layoffs=None))
    second = later_job(agent)
    research(agent, second["id"])
    item = topic_item(summary(agent, second["id"]), "layoffs")
    assert item["payload"]["not_found"] is True
    assert item["payload"]["reused_finished_on"] == (TODAY - timedelta(days=90)).isoformat()
    assert "Northwind layoffs" not in searched(web)


def test_research_older_than_90_days_is_searched_again(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], (TODAY - timedelta(days=91)).isoformat(), company_items())
    second = later_job(agent)
    research(agent, second["id"])
    data = summary(agent, second["id"])
    assert "reused_finished_on" not in topic_item(data, "what_it_does")["payload"]
    assert COMPANY_SEARCHES <= searched(web)


def test_chain_reuse_keeps_original_finish_date(agent: TestClient) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-01", company_items())
    second = later_job(agent)
    research(agent, second["id"])
    third = add_app(agent, position="Analyst III")
    research(agent, third["id"])
    item = topic_item(summary(agent, third["id"]), "what_it_does")
    assert item["payload"]["reused_finished_on"] == "2026-12-01"
    assert item["payload"]["reused_from_application_id"] == second["id"]


def test_people_refresh_adds_and_drops_local_people(agent: TestClient, web) -> None:
    ready(agent)
    kept = agent.post(
        "/api/people",
        json={"name": "Casey Nguyen", "company": "Northwind", "how_known": "Former coworker"},
    ).json()
    gone = agent.post(
        "/api/people",
        json={"name": "Morgan Hale", "company": "Northwind", "how_known": "Classmate"},
    ).json()
    first = add_app(agent)
    seed_run(
        first["id"],
        "2026-12-20",
        company_items(
            people=[
                {
                    "person_id": kept["id"],
                    "name": "Casey Nguyen",
                    "company": "Northwind",
                    "how_known": "Former coworker",
                    "statement": "Casey worked with the mapping team.",
                    "supporting_text": "Former coworker",
                },
                {
                    "person_id": gone["id"],
                    "name": "Morgan Hale",
                    "company": "Northwind",
                    "how_known": "Classmate",
                    "statement": "Morgan was a classmate.",
                    "supporting_text": "Classmate",
                },
            ]
        ),
    )
    agent.delete(f"/api/people/{gone['id']}")
    added = agent.post(
        "/api/people",
        json={
            "name": "Riley Chen",
            "company": "Northwind",
            "how_known": "Meetup",
            "email": "riley@example.com",
            "notes": "Private note",
        },
    ).json()
    second = later_job(agent)
    research(agent, second["id"])
    people = topic_item(summary(agent, second["id"]), "people_known")["payload"]["people"]
    names = {person["name"] for person in people}
    assert names == {"Casey Nguyen", "Riley Chen"}
    added_entry = next(person for person in people if person["person_id"] == added["id"])
    assert added_entry["how_known"] == "Meetup"
    assert "email" not in added_entry and "notes" not in added_entry
    earlier = topic_item(summary(agent, first["id"]), "people_known")["payload"]["people"]
    assert {person["name"] for person in earlier} == {"Casey Nguyen", "Morgan Hale"}
    assert not any("people" in query.casefold() for query in searched(web))


def test_new_company_is_researched_from_scratch(agent: TestClient, web) -> None:
    ready(agent)
    saved = add_app(agent, company="Contoso", position="Analyst")
    run = run_of(agent, research(agent, saved["id"])["id"])
    queries = searched(web)
    assert "Contoso company overview" in queries
    assert "Contoso layoffs" in queries
    assert "site:linkedin.com/in Contoso recruiter" in queries
    data = summary(agent, saved["id"])
    assert topic_item(data, "what_it_does")["state"] == "waiting"
    assert "reused_finished_on" not in topic_item(data, "what_it_does")["payload"]
    assert run["state"] == "finished"
    assert items_of(data, "cover_letter") == []


def test_different_company_does_not_receive_findings(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-20", company_items())
    other = add_app(agent, company="Northwind Analytics", position="Analyst")
    research(agent, other["id"])
    data = summary(agent, other["id"])
    assert "reused_finished_on" not in topic_item(data, "what_it_does")["payload"]
    assert "Northwind Analytics company overview" in searched(web)


def test_company_key_match_reuses_research(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent, company="  North   Wind ")
    seed_run(first["id"], "2026-12-20", company_items(what="North Wind makes maps."))
    second = add_app(agent, company="north wind", position="Analyst")
    research(agent, second["id"])
    item = topic_item(summary(agent, second["id"]), "what_it_does")
    assert item["payload"]["facts"][0]["statement"] == "North Wind makes maps."
    assert "north wind company overview" not in {query.casefold() for query in searched(web)}


def test_missing_search_still_finishes_research(agent: TestClient) -> None:
    ready(agent)
    saved = add_app(agent)
    from backend.app import agent_web

    agent_web.set_searcher(None)
    run = research(agent, saved["id"])
    data = run_of(agent, run["id"])
    assert data["state"] == "finished"
    assert any(step["detail"].startswith("Web research is unavailable") for step in data["steps"])
    assert summary(agent, saved["id"])["fit"]["available"] is True


def test_reuse_fields_and_approval_stay_on_the_later_job(agent: TestClient, writer) -> None:
    ready(agent)
    first = add_app(agent)
    seeded = seed_run(
        first["id"],
        "2026-12-20",
        company_items(states={"what_it_does": "approved", "layoffs": "waiting", "size": "waiting"}),
    )
    second = later_job(agent)
    research(agent, second["id"])
    data = summary(agent, second["id"])
    what = topic_item(data, "what_it_does")
    layoffs = topic_item(data, "layoffs")
    assert what["payload"]["reused_from_company"] == "Northwind"
    assert what["payload"]["reused_from_position"] == "Data Analyst"
    assert what["payload"]["reused_finished_on"] == "2026-12-20"
    assert what["state"] == "approved"
    assert layoffs["state"] == "waiting"
    discarded = agent.patch(f"/api/jobs/agent/items/{layoffs['id']}", json={"action": "discard"})
    assert discarded.status_code == 200
    size = topic_item(data, "size")
    approved = agent.patch(f"/api/jobs/agent/items/{size['id']}", json={"action": "approve"})
    assert approved.status_code == 200
    source = summary(agent, first["id"])
    assert topic_item(source, "layoffs")["state"] == "waiting"
    assert topic_item(source, "size")["state"] == "waiting"
    assert topic_item(source, "what_it_does")["id"] == seeded["items"][0]["id"]
    draft(agent, second["id"])
    approved_text = "\n".join(call["user"] for call in writer.calls if call["task"] == "comparison")
    assert "Northwind makes maps." in approved_text


def test_newest_kept_result_is_copied(agent: TestClient) -> None:
    ready(agent)
    older = add_app(agent)
    seed_run(older["id"], "2026-12-10", company_items(what="Older fact."))
    newer = add_app(agent, position="Analyst II")
    seed_run(newer["id"], "2026-12-18", company_items(what="Newer fact.", states={"what_it_does": "approved"}))
    later = add_app(agent, position="Analyst III")
    research(agent, later["id"])
    item = topic_item(summary(agent, later["id"]), "what_it_does")
    assert item["payload"]["facts"][0]["statement"] == "Newer fact."
    assert item["payload"]["reused_from_application_id"] == newer["id"]
    assert item["state"] == "approved"


def test_incomplete_discarded_and_unfinished_runs_are_not_reused(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(
        first["id"],
        "2026-12-20",
        company_items(incomplete={"layoffs": "Stopped at the 10-minute limit."}),
    )
    second = later_job(agent)
    research(agent, second["id"])
    data = summary(agent, second["id"])
    assert topic_item(data, "what_it_does")["payload"].get("reused_finished_on") == "2026-12-20"
    assert "reused_finished_on" not in topic_item(data, "layoffs")["payload"]
    assert "Northwind layoffs" in searched(web)
    assert "Northwind company overview" not in searched(web)


def test_discarded_topic_is_searched_when_no_kept_result(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seeded = seed_run(first["id"], "2026-12-20", company_items(layoffs="Northwind had layoffs."))
    layoff = next(item for item in seeded["items"] if item["payload"].get("topic") == "layoffs")
    agent.patch(f"/api/jobs/agent/items/{layoff['id']}", json={"action": "discard"})
    second = later_job(agent)
    research(agent, second["id"])
    item = topic_item(summary(agent, second["id"]), "layoffs")
    assert "reused_finished_on" not in item["payload"]
    assert "Northwind layoffs" in searched(web)


def test_newer_discard_does_not_block_older_kept_result(agent: TestClient) -> None:
    ready(agent)
    older = add_app(agent)
    seed_run(older["id"], "2026-12-10", company_items(layoffs="Older layoffs."))
    newer = add_app(agent, position="Analyst II")
    seeded = seed_run(newer["id"], "2026-12-18", company_items(layoffs="Newer layoffs."))
    layoff = next(item for item in seeded["items"] if item["payload"].get("topic") == "layoffs")
    agent.patch(f"/api/jobs/agent/items/{layoff['id']}", json={"action": "discard"})
    later = add_app(agent, position="Analyst III")
    research(agent, later["id"])
    item = topic_item(summary(agent, later["id"]), "layoffs")
    assert item["payload"]["facts"][0]["statement"] == "Older layoffs."
    assert item["payload"]["reused_from_application_id"] == older["id"]


@pytest.mark.parametrize("state", ["running", "cancelled", "failed", "time_limit"])
def test_unfinished_runs_are_not_sources(agent: TestClient, web, state: str) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-20", company_items(), state=state)
    second = later_job(agent)
    research(agent, second["id"])
    assert "reused_finished_on" not in topic_item(summary(agent, second["id"]), "what_it_does")["payload"]
    assert "Northwind company overview" in searched(web)


def test_rerun_does_not_search_topics_this_job_discarded(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-20", company_items(layoffs="Northwind had layoffs."))
    second = later_job(agent)
    research(agent, second["id"])
    layoffs = topic_item(summary(agent, second["id"]), "layoffs")
    agent.patch(f"/api/jobs/agent/items/{layoffs['id']}", json={"action": "discard"})
    web.searches.clear()
    research(agent, second["id"])
    data = summary(agent, second["id"])
    kept = next(item for item in items_of(data, "research") if item["payload"].get("topic") == "layoffs")
    assert topic_item(data, "what_it_does")["payload"]["reused_finished_on"] == "2026-12-20"
    assert kept["id"] == layoffs["id"]
    assert kept["state"] == "discarded"
    assert "Northwind company overview" not in searched(web)
    assert "Northwind layoffs" not in searched(web)
    later = add_app(agent, position="Analyst III")
    web.searches.clear()
    research(agent, later["id"])
    assert "Northwind layoffs" in searched(web) or topic_item(summary(agent, later["id"]), "layoffs")["payload"].get(
        "reused_finished_on"
    )


def test_discard_on_one_job_does_not_close_layoffs_on_a_later_job(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    research(agent, first["id"])
    layoffs = topic_item(summary(agent, first["id"]), "layoffs")
    agent.patch(f"/api/jobs/agent/items/{layoffs['id']}", json={"action": "discard"})
    second = later_job(agent)
    web.searches.clear()
    research(agent, second["id"])
    item = topic_item(summary(agent, second["id"]), "layoffs")
    assert item["state"] == "waiting"
    assert "Northwind layoffs" in searched(web)


def test_deleting_source_job_keeps_later_copy(agent: TestClient) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-20", company_items())
    second = later_job(agent)
    research(agent, second["id"])
    copied = topic_item(summary(agent, second["id"]), "what_it_does")
    assert agent.delete(f"/api/jobs/applications/{first['id']}").status_code == 200
    kept = topic_item(summary(agent, second["id"]), "what_it_does")
    assert kept["id"] == copied["id"]
    assert kept["payload"]["facts"][0]["statement"] == "Northwind makes maps."


def test_agent_path_skips_reused_company_search(agent: TestClient, web) -> None:
    ready(agent)
    first = add_app(agent)
    seed_run(first["id"], "2026-12-20", company_items())
    jobs_graph.set_chat_model(
        ScriptedChatModel(
            script=[
                {"name": "search_web", "args": {"query": "Northwind company overview", "kind": "web", "reason": "Check."}},
                {"name": "finish", "args": {"reason": "Research is done."}},
            ]
        )
    )
    second = later_job(agent)
    run = run_of(agent, research(agent, second["id"])["id"])
    assert "Northwind company overview" not in searched(web)
    assert any(step.get("outcome") == "refused" for step in run["steps"])
    assert topic_item(summary(agent, second["id"]), "what_it_does")["payload"]["reused_finished_on"] == "2026-12-20"
