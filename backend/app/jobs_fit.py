from __future__ import annotations

import re

from backend.app import agent_text, db, jobs_agent

PARTS = (
    ("skills", "fit_skills", 80),
    ("experience", "fit_experience", 81),
    ("goals", "fit_goals", 82),
)
EVIDENCE_MISSING = "The resume evidence for this score was not found in the resume."
LOCATION_RE = re.compile(
    r"(?i)\b(?:location|based in|located in|office in|role is in)\s*[:\-]?\s*([^\n.;]+)"
)
REMOTE_RE = re.compile(r"(?i)\b(fully remote|remote|hybrid|on-?site|in[- ]office|in office)\b")
AUTH_RE = re.compile(
    r"(?i)([^\n.]{0,80}(?:must be authorized to work|no sponsorship|sponsorship is not available|"
    r"will not sponsor|must be a (?:u\.?s\.? )?citizen|work authorization required)[^\n.]{0,40})"
)


def round_half_up(value: float) -> int:
    return int(value + 0.5)


def _whole_score(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and not value.is_integer():
        return None
    score = int(value)
    if score < 0 or score > 100:
        return None
    return score


def score_parts(ctx) -> None:
    profile = ctx.profile or {}
    goals = (profile.get("career_goals") or "").strip()
    partial = not goals
    wanted = ["skills", "experience"] + ([] if partial else ["goals"])
    request = (
        'Return {"skills": {"score": int, "reason": string, "evidence": string}, '
        '"experience": {"score": int, "reason": string, "evidence": string}'
        + (', "goals": {"score": int, "reason": string, "evidence": string}' if not partial else "")
        + "}. Score each part from 0 to 100. Evidence must quote the resume. Do not return a total."
    )
    instructions = (
        "Score how the resume fits this job. Use only the resume, the posting, and the career goals when given. "
        "Never add a skill or experience that is not in the resume. Quote resume evidence exactly."
    )
    parts = [jobs_agent._data("job", ctx.job), jobs_agent._data("resume", ctx.resume)]
    if goals:
        parts.append(jobs_agent._data("career goals", goals))
    try:
        data = ctx.runner.write("fit_score", instructions, request, parts, "fit")
    except Exception as exc:
        data = {}
        ctx.runner.log("error", str(exc) or "The fit score could not be written", "fit")
    db.delete_open_agent_items(ctx.application["id"], db.FIT_KINDS)
    for name, kind, order in PARTS:
        if name not in wanted:
            continue
        raw = data.get(name) if isinstance(data.get(name), dict) else {}
        score = _whole_score(raw.get("score"))
        reason = raw.get("reason").strip() if isinstance(raw.get("reason"), str) else ""
        evidence = raw.get("evidence").strip() if isinstance(raw.get("evidence"), str) else ""
        state = "waiting"
        message = None
        unscored = None
        if score is None or not reason:
            state = "check_failed"
            unscored = "This part could not be scored."
            message = unscored
        elif not agent_text.quote_in_resume(evidence, ctx.resume):
            state = "check_failed"
            unscored = EVIDENCE_MISSING
            message = EVIDENCE_MISSING
            score = None
        ctx.save(
            kind,
            "fit",
            state=state,
            check_message=message,
            sort_order=order,
            payload={
                "score": score,
                "reason": reason,
                "evidence": evidence,
                **({"unscored_reason": unscored} if unscored else {}),
            },
        )
    db.save_fit_score(
        {
            "application_id": ctx.application["id"],
            "run_id": ctx.run["id"],
            "partial": partial,
            "career_goals_used": goals or None,
            "profile_note": None,
        }
    )
    db.save_fit_checks(ctx.application["id"], check_posting(profile, ctx.application.get("description") or ""))


def _tokens(text: str) -> list[str]:
    return [part.strip().casefold() for part in re.split(r"[,;/]| and ", text) if part.strip()]


def _stated_location(posting: str) -> str:
    match = LOCATION_RE.search(posting or "")
    return match.group(1).strip() if match else ""


def check_location(preference: str, posting: str) -> tuple[str, str]:
    if not preference.strip():
        return "not_checked", ""
    stated = _stated_location(posting)
    if not stated:
        return "not_checked", ""
    wanted = _tokens(preference)
    found = stated.casefold()
    if not wanted:
        return "not_checked", ""
    if any(token in found for token in wanted):
        return "no_conflict", stated
    if re.search(r"[A-Za-z]", stated):
        return "conflict", stated
    return "not_checked", ""


def _remote_stance(text: str) -> str | None:
    folded = (text or "").casefold()
    remote = bool(re.search(r"\b(fully remote|remote only|remote)\b", folded))
    onsite = bool(re.search(r"\b(on-?site|in[- ]office|in office)\b", folded))
    hybrid = "hybrid" in folded
    if hybrid and not remote and not onsite:
        return "hybrid"
    if remote and onsite:
        return None
    if remote:
        return "remote"
    if onsite:
        return "onsite"
    if hybrid:
        return "hybrid"
    return None


def check_remote(preference: str, posting: str) -> tuple[str, str]:
    if not preference.strip():
        return "not_checked", ""
    match = REMOTE_RE.search(posting or "")
    if not match:
        return "not_checked", ""
    quote = match.group(0)
    wanted = _remote_stance(preference)
    stated = _remote_stance(posting)
    if wanted is None or stated is None:
        return "not_checked", ""
    if wanted == stated or stated == "hybrid" or wanted == "hybrid":
        return "no_conflict", quote
    return "conflict", quote


def check_authorization(preference: str, posting: str) -> tuple[str, str]:
    if not preference.strip():
        return "not_checked", ""
    match = AUTH_RE.search(posting or "")
    if not match:
        return "not_checked", ""
    quote = match.group(1).strip()
    user = preference.casefold()
    stated = quote.casefold()
    needs_sponsor = any(word in user for word in ("need sponsorship", "requires sponsorship", "need a visa", "h-1b", "h1b"))
    no_sponsor = any(word in stated for word in ("no sponsorship", "sponsorship is not available", "will not sponsor"))
    citizen_required = "citizen" in stated
    user_citizen = "citizen" in user
    authorized = "authorized" in user or "citizen" in user or "green card" in user
    if no_sponsor and needs_sponsor:
        return "conflict", quote
    if citizen_required and not user_citizen and ("not a citizen" in user or needs_sponsor):
        return "conflict", quote
    if "must be authorized" in stated and authorized and not needs_sponsor:
        return "no_conflict", quote
    if no_sponsor and ("authorized" in user and not needs_sponsor):
        return "no_conflict", quote
    return "not_checked", ""


def check_posting(profile: dict | None, posting: str) -> dict:
    profile = profile or {}
    location_result, location_quote = check_location(profile.get("preferred_locations") or "", posting)
    remote_result, remote_quote = check_remote(profile.get("remote_preference") or "", posting)
    authorization_result, authorization_quote = check_authorization(profile.get("work_authorization") or "", posting)
    return {
        "location_result": location_result,
        "location_quote": location_quote,
        "remote_result": remote_result,
        "remote_quote": remote_quote,
        "authorization_result": authorization_result,
        "authorization_quote": authorization_quote,
    }


def fit_summary(application_id: str, profile: dict | None) -> dict:
    row = db.get_fit_score(application_id)
    if row is None:
        return {"available": False}
    goals_now = ((profile or {}).get("career_goals") or "").strip()
    used = (row.get("career_goals_used") or "").strip()
    note = "This score used the earlier Profile." if goals_now != used else None
    if note != row.get("profile_note"):
        db.update_fit_score_note(application_id, note)
    kinds = ("fit_skills", "fit_experience") if row["partial"] else ("fit_skills", "fit_experience", "fit_goals")
    items = [
        item
        for item in db.list_agent_items(application_id)
        if item["kind"] in kinds and item["run_id"] == row["run_id"]
    ]
    by_kind = {item["kind"]: item for item in items}
    parts = []
    waiting = False
    blocked = False
    scores = {}
    for kind in kinds:
        item = by_kind.get(kind)
        if item is None:
            blocked = True
            parts.append({"kind": kind, "state": "missing"})
            continue
        payload = item.get("payload") or {}
        parts.append(
            {
                "id": item["id"],
                "kind": kind,
                "state": item["state"],
                "score": payload.get("score"),
                "reason": payload.get("reason"),
                "evidence": payload.get("evidence"),
                "unscored_reason": payload.get("unscored_reason"),
            }
        )
        if item["state"] == "waiting":
            waiting = True
        elif item["state"] != "approved" or payload.get("score") is None:
            blocked = True
        else:
            scores[kind] = int(payload["score"])
    if waiting:
        total_state, total = "waiting", None
    elif blocked or len(scores) != len(kinds):
        total_state, total = "not_available", None
    elif row["partial"]:
        total_state = "final"
        total = round_half_up(scores["fit_skills"] * 0.53 + scores["fit_experience"] * 0.47)
    else:
        total_state = "final"
        total = round_half_up(
            scores["fit_skills"] * 0.40 + scores["fit_experience"] * 0.35 + scores["fit_goals"] * 0.25
        )
    return {
        "available": True,
        "label": "Partial score" if row["partial"] else "Fit score",
        "partial": row["partial"],
        "total": total,
        "total_state": total_state,
        "profile_note": note,
        "parts": parts,
    }


def checks_summary(application_id: str) -> dict | None:
    row = db.get_fit_checks(application_id)
    if row is None:
        return None
    return {
        "location": {"result": row["location_result"], "quote": row["location_quote"]},
        "remote": {"result": row["remote_result"], "quote": row["remote_quote"]},
        "authorization": {"result": row["authorization_result"], "quote": row["authorization_quote"]},
    }
