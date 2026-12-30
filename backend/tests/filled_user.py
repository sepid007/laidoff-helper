"""Fills one user with made-up data: at least one row in every private table."""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from uuid import uuid4

from backend.app import db
from backend.app.current_user import as_user
from backend.app.journal_crypto import derive_key, encrypt, new_salt, verifier
from backend.app.reminder_job import sync_reminders

JOURNAL_PASSWORD = "journal words {tag}"


def fill(user_id: str, tag: str) -> dict[str, str]:
    """Every text value contains `tag`, so a leak is easy to find. Returns the new IDs."""
    with as_user(user_id):
        return fill_current(tag)


def fill_current(tag: str) -> dict[str, str]:
    ids: dict[str, str] = {}
    db.save_profile({"name": f"Person {tag}", "email": f"{tag}@example.com", "career_goals": f"goals {tag}"})

    ids["file_id"] = uuid4().hex
    db.insert_file(_file(ids["file_id"], tag, "termination"), f"file text {tag}".encode())
    document = uuid4().hex
    db.insert_money_document(_file(document, tag, "money"), f"document text {tag}".encode())
    ids["document_id"] = document
    ids["resume_id"] = uuid4().hex
    db.insert_resume(_file(ids["resume_id"], tag, "resume"), f"resume text {tag}".encode())

    task = db.add_task(f"task {tag}")
    db.append_note(task["id"], f"note {tag}")
    ids["task_id"] = task["id"]

    salt = new_salt()
    key = derive_key(JOURNAL_PASSWORD.format(tag=tag), salt)
    db.create_journal_lock(salt.hex(), verifier(key).hex())
    ciphertext, nonce, tag_bytes = encrypt(key, "2026-12-20", f"journal {tag}")
    db.save_journal_row(
        {
            "entry_date": "2026-12-20",
            "ciphertext": ciphertext,
            "nonce": nonce,
            "tag": tag_bytes,
            "word_count": 2,
            "updated_at": db.utc_now(),
        }
    )

    event = db.save_event(_event(f"event {tag}"))
    sync_reminders(event, ["1_hour"])
    ids["event_id"] = event["id"]
    certification = db.save_event(_event(f"certify {tag}"))
    db.save_certification(True, "2027-03-01")
    db.add_certification_event(certification["id"], "2027-03-01")

    person = db.save_person(
        {"name": f"Contact {tag}", "email": f"contact-{tag}@example.com", "company": "Northwind", "notes": f"notes {tag}"}
    )
    ids["person_id"] = person["id"]
    contact = db.save_contact(
        {"person_id": person["id"], "contacted_on": "2026-12-01", "how": "Email", "result": "Replied", "notes": f"talk {tag}"}
    )
    ids["contact_id"] = contact["id"]
    follow_up = db.save_follow_up({"person_id": person["id"], "follow_up_on": "2027-02-01", "status": "open"})
    ids["follow_up_id"] = follow_up["id"]

    db.save_money_settings(123_400, 8)
    db.save_unemployment({"weekly_amount_cents": 45_000, "start_date": "2027-01-01", "end_date": "2027-06-01"})
    for key_name, table, record in (
        ("severance_id", "money_severance", {"amount_cents": 700_100, "pay_date": "2027-01-15"}),
        ("income_id", "money_income", {"amount_cents": 80_200, "arrives_on": "2027-01-20"}),
        (
            "bill_id",
            "money_bills",
            {
                "amount_cents": 90_300,
                "due_date": "2027-01-10",
                "frequency": "monthly",
                "lender": f"lender {tag}",
                "priority": "must_pay",
            },
        ),
        (
            "spending_id",
            "money_spendings",
            {
                "category": "shopping",
                "name": f"spending {tag}",
                "amount_cents": 1_100,
                "frequency": "monthly",
                "paid_on": "2027-01-05",
                "can_cut": 1,
                "counts_in_runway": 1,
                "cut_confirmed": 0,
            },
        ),
    ):
        ids[key_name] = db.insert_money_row(table, {"id": uuid4().hex, **record})["id"]
    ids["draft_id"] = db.insert_money_row(
        "money_hardship_drafts",
        {
            "id": uuid4().hex,
            "bill_id": ids["bill_id"],
            "reason": f"reason {tag}",
            "request_kind": "pause",
            "duration": "2 months",
            "body": f"letter {tag}",
            "updated_at": db.utc_now(),
        },
    )["id"]

    application = db.save_application(
        {
            "company": "Northwind",
            "position": f"Analyst {tag}",
            "description": f"posting {tag}",
            "notes": f"job notes {tag}",
            "status": "Applied",
            "applied_on": "2026-12-10",
            "resume_id": ids["resume_id"],
        }
    )
    ids["application_id"] = application["id"]
    change = db.add_status_change(application["id"], "Applied", "2026-12-10", True)
    ids["activity_id"] = db.save_activity({"activity_on": "2026-12-11", "company": f"activity {tag}"})["id"]

    run = db.create_agent_run({"kind": "research", "application_id": application["id"], "resume_text": f"resume {tag}"})
    db.add_agent_step(run["id"], db.utc_now(), "search", f"step {tag}")
    ids["run_id"] = run["id"]
    ids["item_id"] = db.insert_agent_item(
        {"application_id": application["id"], "run_id": run["id"], "kind": "cover_letter", "text": f"letter text {tag}"}
    )["id"]
    ids["question_id"] = db.insert_agent_question(
        {"application_id": application["id"], "run_id": run["id"], "question": f"question {tag}"}
    )["id"]
    suggestion = db.insert_agent_suggestion(
        {
            "application_id": application["id"],
            "status_change_id": change["id"],
            "kind": "interview_event",
            "note": f"suggestion {tag}",
        }
    )
    assert suggestion is not None
    ids["suggestion_id"] = suggestion["id"]
    ids["followup_suggestion_id"] = db.insert_followup_suggestion(
        {"application_id": application["id"], "sequence": 1, "proposed_on": "2027-01-10"}
    )["id"]
    db.save_fit_score({"application_id": application["id"], "run_id": run["id"], "career_goals_used": f"goals {tag}"})
    db.save_fit_checks(
        application["id"],
        {"location_result": "ok", "remote_result": "ok", "authorization_result": "ok", "location_quote": f"quote {tag}"},
    )
    db.insert_applied_copy({"application_id": application["id"], "applied_on": "2026-12-10", "posting_text": f"posting {tag}"})
    db.save_app_setting("search_provider", "tavily")
    db.save_search_cache("tavily", f"query {tag}", "web", "[]", db.utc_now())
    return ids


def _file(file_id: str, tag: str, kind: str) -> dict:
    return {
        "id": file_id,
        "original_name": f"{kind}-{tag}.txt",
        "stored_name": f"{file_id}.txt",
        "content_type": "text/plain",
        "size_bytes": 10,
        "uploaded_at": db.utc_now(),
    }


def _event(title: str) -> dict:
    return {
        "event_type": "reminder",
        "title": title,
        "starts_at_utc": "2027-03-01T17:00:00+00:00",
        "time_zone": "America/Los_Angeles",
    }


def table_rows(path: Path) -> dict[str, list[tuple]]:
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        names = [
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        return {name: sorted(connection.execute(f'SELECT * FROM "{name}"').fetchall(), key=repr) for name in names}
    finally:
        connection.close()


def file_hashes(folder: Path) -> dict[str, str]:
    return {
        str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def snapshot(user_id: str) -> tuple[dict, dict]:
    with as_user(user_id):
        return table_rows(db.db_path()), file_hashes(db.uploads_dir())
