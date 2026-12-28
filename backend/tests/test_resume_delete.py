from fastapi.testclient import TestClient

from backend.app import db
from backend.tests.test_jobs_agent import (  # noqa: F401
    add_app,
    agent,
    change,
    clock,
    draft,
    fixed_today,
    research,
    run_now,
    upload_resume,
    web,
    writer,
)


def _edd_snapshot(client: TestClient) -> dict:
    return client.get("/api/jobs/edd").json()


def test_delete_preview_lists_pasted_text_drafts_and_applied_copies(agent: TestClient) -> None:
    resume = upload_resume(agent)
    saved = add_app(agent)
    research(agent, saved["id"], resume_text="Alex Rivera\nBuilt 14 SQL dashboards used by 300 sales staff.")
    draft(agent, saved["id"])
    letter = next(item for item in agent.get(f"/api/jobs/applications/{saved['id']}/agent").json()["items"] if item["kind"] == "cover_letter")
    agent.patch(f"/api/jobs/agent/items/{letter['id']}", json={"action": "approve"})
    change(agent, saved["id"], "Applied")

    preview = agent.get(f"/api/jobs/resumes/{resume['id']}/delete-preview").json()
    assert preview["pasted_text"]
    assert preview["drafts"]
    assert preview["applied_copies"]
    assert agent.delete(f"/api/jobs/resumes/{resume['id']}").status_code == 409


def test_delete_all_resume_copies_keeps_edd_fields(agent: TestClient) -> None:
    resume = upload_resume(agent)
    saved = add_app(
        agent,
        company="Northwind",
        position="Data Analyst",
        company_address="1 Main St",
        type_of_work="Analysis",
        resume_id=resume["id"],
    )
    research(agent, saved["id"], resume_text="Alex Rivera\nBuilt 14 SQL dashboards used by 300 sales staff.")
    draft(agent, saved["id"])
    letter = next(item for item in agent.get(f"/api/jobs/applications/{saved['id']}/agent").json()["items"] if item["kind"] == "cover_letter")
    agent.patch(f"/api/jobs/agent/items/{letter['id']}", json={"action": "approve"})
    change(agent, saved["id"], "Applied")
    activity = agent.post(
        "/api/jobs/activities",
        json={"activity_on": "2026-12-22", "company": "Job fair", "type_of_work": "Networking", "result": "Met recruiters"},
    )
    assert activity.status_code == 201, activity.text
    before = _edd_snapshot(agent)
    application_before = agent.get(f"/api/jobs/applications/{saved['id']}").json()

    assert agent.delete(f"/api/jobs/resumes/{resume['id']}?copies=delete").status_code == 200
    assert agent.get("/api/jobs/resumes").json()["resumes"] == []
    run = db.list_agent_runs(saved["id"])[0]
    assert not (run.get("resume_text") or "").strip()
    items = agent.get(f"/api/jobs/applications/{saved['id']}/agent").json()["items"]
    assert [item for item in items if item["kind"] in {"cover_letter", "comparison", "referral_request"}] == []
    copy = agent.get(f"/api/jobs/applications/{saved['id']}/applied-copy").json()
    assert copy["available"] is True
    assert copy["resume_text"] == ""
    assert _edd_snapshot(agent) == before
    application_after = agent.get(f"/api/jobs/applications/{saved['id']}").json()
    for field in ("company", "company_address", "position", "type_of_work", "person_contacted", "status", "applied_on"):
        assert application_after[field] == application_before[field]


def test_keep_applied_copies_still_removes_pasted_text_and_drafts(agent: TestClient) -> None:
    resume = upload_resume(agent)
    saved = add_app(agent, resume_id=resume["id"])
    research(agent, saved["id"], resume_text="Alex Rivera\nBuilt 14 SQL dashboards used by 300 sales staff.")
    draft(agent, saved["id"])
    letter = next(item for item in agent.get(f"/api/jobs/applications/{saved['id']}/agent").json()["items"] if item["kind"] == "cover_letter")
    agent.patch(f"/api/jobs/agent/items/{letter['id']}", json={"action": "approve"})
    change(agent, saved["id"], "Applied")
    before_copy = agent.get(f"/api/jobs/applications/{saved['id']}/applied-copy").json()["resume_text"]
    before = _edd_snapshot(agent)

    assert agent.delete(f"/api/jobs/resumes/{resume['id']}?copies=keep").status_code == 200
    run = db.list_agent_runs(saved["id"])[0]
    assert not (run.get("resume_text") or "").strip()
    items = agent.get(f"/api/jobs/applications/{saved['id']}/agent").json()["items"]
    assert [item for item in items if item["kind"] == "cover_letter"] == []
    copy = agent.get(f"/api/jobs/applications/{saved['id']}/applied-copy").json()
    assert copy["resume_text"] == before_copy
    assert "Built 14 SQL dashboards" in copy["resume_text"]
    assert _edd_snapshot(agent) == before
