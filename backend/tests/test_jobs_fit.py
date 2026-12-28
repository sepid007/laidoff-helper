from backend.app import jobs_fit
from backend.tests.test_jobs_agent import (  # noqa: F401
    PROFILE,
    agent,
    clock,
    draft,
    fixed_today,
    items_of,
    ready_app,
    research,
    run_now,
    summary,
    web,
    writer,
)


def test_profile_optional_fields_stay_empty(agent) -> None:
    saved = agent.put("/api/profile", json={**PROFILE, "career_goals": "", "preferred_locations": None})
    assert saved.status_code == 200
    body = agent.get("/api/profile").json()
    assert body["career_goals"] in (None, "")
    assert body["preferred_locations"] in (None, "")
    assert body["remote_preference"] in (None, "")
    assert body["work_authorization"] in (None, "")


def test_fit_parts_wait_and_total_uses_approved_scores(agent, writer) -> None:
    agent.put(
        "/api/profile",
        json={**PROFILE, "career_goals": "Keep doing data analysis."},
    )
    saved = ready_app(agent)
    research(agent, saved["id"])
    data = summary(agent, saved["id"])
    assert items_of(data, "comparison") == []
    parts = data["fit"]["parts"]
    assert {part["kind"] for part in parts} == {"fit_skills", "fit_experience", "fit_goals"}
    assert all(isinstance(part["score"], int) and 0 <= part["score"] <= 100 for part in parts)
    assert data["fit"]["total_state"] == "waiting"
    assert data["fit"]["total"] is None
    for part in parts:
        assert agent.patch(f"/api/jobs/agent/items/{part['id']}", json={"action": "approve"}).status_code == 200
    final = summary(agent, saved["id"])["fit"]
    assert final["label"] == "Fit score"
    assert final["total_state"] == "final"
    assert final["total"] == jobs_fit.round_half_up(80 * 0.40 + 70 * 0.35 + 60 * 0.25)
    assert final["total"] != 99


def test_missing_evidence_rejects_the_part(agent, writer) -> None:
    writer.replies["fit_score"] = {
        "skills": {"score": 80, "reason": "SQL", "evidence": "Managed a team of 30"},
        "experience": {"score": 70, "reason": "Analyst", "evidence": "Data Analyst at Contoso"},
    }
    saved = ready_app(agent)
    research(agent, saved["id"])
    skills = items_of(summary(agent, saved["id"]), "fit_skills")[0]
    assert skills["state"] == "check_failed"
    assert "resume" in (skills["check_message"] or "").lower()


def test_empty_career_goals_make_a_partial_score(agent) -> None:
    saved = ready_app(agent)
    research(agent, saved["id"])
    data = summary(agent, saved["id"])
    assert items_of(data, "fit_goals") == []
    assert data["fit"]["label"] == "Partial score"
    for kind in ("fit_skills", "fit_experience"):
        item = items_of(data, kind)[0]
        agent.patch(f"/api/jobs/agent/items/{item['id']}", json={"action": "approve"})
    final = summary(agent, saved["id"])["fit"]
    assert final["total"] == jobs_fit.round_half_up(80 * 0.53 + 70 * 0.47)


def test_discarded_part_makes_total_unavailable(agent) -> None:
    saved = ready_app(agent)
    research(agent, saved["id"])
    data = summary(agent, saved["id"])
    skills = items_of(data, "fit_skills")[0]
    experience = items_of(data, "fit_experience")[0]
    agent.patch(f"/api/jobs/agent/items/{skills['id']}", json={"action": "discard"})
    agent.patch(f"/api/jobs/agent/items/{experience['id']}", json={"action": "approve"})
    assert summary(agent, saved["id"])["fit"]["total_state"] == "not_available"


def test_location_checks_do_not_guess_or_block_drafting(agent) -> None:
    agent.put(
        "/api/profile",
        json={
            **PROFILE,
            "preferred_locations": "San Francisco",
            "remote_preference": "Remote",
            "work_authorization": "I need sponsorship",
        },
    )
    saved = ready_app(agent)
    agent.put(
        f"/api/jobs/applications/{saved['id']}",
        json={
            "company": "Northwind",
            "position": "Data Analyst",
            "description": (
                "Location: Oakland. This role is on-site. "
                "Candidates must be authorized to work and no sponsorship is available."
            ),
        },
    )
    research(agent, saved["id"])
    checks = summary(agent, saved["id"])["fit_checks"]
    assert checks["location"]["result"] == "conflict"
    assert "Oakland" in checks["location"]["quote"]
    assert checks["remote"]["result"] == "conflict"
    assert checks["authorization"]["result"] == "conflict"
    assert "no sponsorship" in checks["authorization"]["quote"].lower()
    draft(agent, saved["id"])
    assert items_of(summary(agent, saved["id"]), "cover_letter")


def test_empty_or_unclear_checks_are_not_checked(agent) -> None:
    saved = ready_app(agent)
    research(agent, saved["id"])
    checks = summary(agent, saved["id"])["fit_checks"]
    assert checks["location"]["result"] == "not_checked"
    assert checks["remote"]["result"] == "not_checked"
    assert checks["authorization"]["result"] == "not_checked"
