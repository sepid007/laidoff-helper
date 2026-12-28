from datetime import date, timedelta

from backend.app import db
from backend.tests.test_jobs_agent import (  # noqa: F401
    TODAY,
    add_app,
    agent,
    change,
    clock,
    fixed_today,
    ready_app,
    run_now,
    suggestions,
    summary,
    web,
    writer,
)


def test_no_follow_up_at_seven_days_and_one_after_ten(agent) -> None:
    saved = add_app(agent)
    change(agent, saved["id"], "Applied", (TODAY - timedelta(days=7)).isoformat())
    assert suggestions(agent, saved["id"]) == []
    change(agent, saved["id"], "Saved")
    change(agent, saved["id"], "Applied", (TODAY - timedelta(days=10)).isoformat())
    found = suggestions(agent, saved["id"])
    assert len(found) == 1
    assert found[0]["kind"] == "follow_up"
    assert len(suggestions(agent, saved["id"])) == 1


def test_status_change_stops_follow_up_and_notes_do_not(agent) -> None:
    saved = add_app(agent)
    change(agent, saved["id"], "Applied", (TODAY - timedelta(days=10)).isoformat())
    agent.put(
        f"/api/jobs/applications/{saved['id']}",
        json={
            "company": "Northwind",
            "position": "Data Analyst",
            "description": "Analyze sales data.",
            "notes": "Called the recruiter",
            "person_contacted": "Pat",
        },
    )
    assert len(suggestions(agent, saved["id"])) == 1
    change(agent, saved["id"], "Interview")
    waiting = [row for row in suggestions(agent, saved["id"]) if row["kind"] == "follow_up"]
    assert waiting
    later = add_app(agent, position="Other role")
    change(agent, later["id"], "Applied", (TODAY - timedelta(days=3)).isoformat())
    change(agent, later["id"], "Interview")
    assert [row for row in suggestions(agent, later["id"]) if row["kind"] == "follow_up"] == []


def test_second_follow_up_waits_for_decision_and_ten_more_days(agent, monkeypatch) -> None:
    saved = add_app(agent)
    change(agent, saved["id"], "Applied", (TODAY - timedelta(days=10)).isoformat())
    [first] = suggestions(agent, saved["id"])
    agent.patch(f"/api/jobs/agent/suggestions/{first['id']}", json={"action": "approve", "date": "2026-12-25"})
    db.update_followup_suggestion(first["id"], decided_at=f"{TODAY.isoformat()}T17:00:00+00:00")
    assert suggestions(agent, saved["id"]) == []
    monkeypatch.setattr("backend.app.db.local_today", lambda: (TODAY + timedelta(days=10)).isoformat())
    second = suggestions(agent, saved["id"])
    assert len(second) == 1
    agent.patch(f"/api/jobs/agent/suggestions/{second[0]['id']}", json={"action": "dismiss"})
    monkeypatch.setattr("backend.app.db.local_today", lambda: (TODAY + timedelta(days=30)).isoformat())
    assert suggestions(agent, saved["id"]) == []


def test_old_waiting_follow_up_counts_and_is_not_duplicated(agent) -> None:
    saved = add_app(agent)
    change(agent, saved["id"], "Applied")
    history = agent.get(f"/api/jobs/applications/{saved['id']}").json()["history"]
    applied = next(row for row in history if row["status"] == "Applied")
    db.insert_agent_suggestion(
        {
            "application_id": saved["id"],
            "status_change_id": applied["id"],
            "kind": "follow_up",
            "proposed_on": TODAY.isoformat(),
        }
    )
    found = [row for row in suggestions(agent, saved["id"]) if row["kind"] == "follow_up"]
    assert len(found) == 1
