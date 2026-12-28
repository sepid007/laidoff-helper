from __future__ import annotations

import json
import re

from backend.app import db
from backend.app.money_text import extract_text

DRAFT_KINDS = {"comparison", "cover_letter", "referral_request", "practice_questions"}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip().casefold()


def _contains_resume(haystack: str, resume_text: str) -> bool:
    needle = _normalize(resume_text)
    blob = _normalize(haystack)
    if len(needle) < 20 or not blob:
        return False
    if needle in blob:
        return True
    words = needle.split()
    if len(words) < 5:
        return False
    for index in range(0, len(words) - 4):
        stretch = " ".join(words[index : index + 5])
        if len(stretch) >= 20 and stretch in blob:
            return True
    return False


def resume_file_text(resume: dict) -> str:
    path = db.uploads_dir() / resume["stored_name"]
    if not path.exists():
        return ""
    return extract_text(path, resume["original_name"]).strip()


def _label(application: dict) -> dict:
    return {
        "application_id": application["id"],
        "company": application["company"],
        "position": application["position"],
    }


def resume_copies(resume: dict) -> dict:
    resume_text = resume_file_text(resume)
    pasted: list[dict] = []
    drafts: list[dict] = []
    applied: list[dict] = []
    for application in db.list_applications():
        label = _label(application)
        uses_resume = application.get("resume_id") == resume["id"]
        for run in db.list_agent_runs(application["id"]):
            pasted_text = (run.get("resume_text") or "").strip()
            if not pasted_text:
                continue
            if run.get("resume_id") == resume["id"] or _contains_resume(pasted_text, resume_text) or _contains_resume(resume_text, pasted_text):
                pasted.append({**label, "run_id": run["id"], "kind": run["kind"]})
        for item in db.list_agent_items(application["id"], include_discarded=True):
            if item["kind"] not in DRAFT_KINDS:
                continue
            blob = " ".join(
                [
                    item.get("text") or "",
                    json.dumps(item.get("payload") or {}),
                ]
            )
            if item.get("resume_id") == resume["id"] or _contains_resume(blob, resume_text):
                drafts.append({**label, "item_id": item["id"], "kind": item["kind"]})
        copy = db.get_applied_copy(application["id"])
        if copy and (copy.get("resume_text") or "").strip():
            if uses_resume or _contains_resume(copy["resume_text"], resume_text) or _contains_resume(resume_text, copy["resume_text"]):
                applied.append(label)
    return {
        "resume_id": resume["id"],
        "original_name": resume["original_name"],
        "pasted_text": pasted,
        "drafts": drafts,
        "applied_copies": applied,
    }


def delete_resume_copies(resume: dict, *, keep_applied_copies: bool) -> None:
    preview = resume_copies(resume)
    for item in preview["pasted_text"]:
        db.clear_run_resume_text(item["run_id"])
    for item in preview["drafts"]:
        db.delete_agent_item(item["item_id"])
    if not keep_applied_copies:
        for item in preview["applied_copies"]:
            db.clear_applied_resume_text(item["application_id"])
    db.unlink_resume(resume["id"])
    db.delete_resume(resume["id"])
