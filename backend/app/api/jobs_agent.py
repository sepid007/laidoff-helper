from __future__ import annotations

from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, Response

from backend.app import agent_tracing, agent_web, db, jobs_agent, jobs_letter, money_ai
from backend.app.api.events import event_out, validated_event
from backend.app.api.people import local_time_zone
from backend.app.models import (
    AgentItemOut,
    AgentQuestionOut,
    AgentRunOut,
    AgentStatusOut,
    AgentSummaryOut,
    EventIn,
    ItemActionIn,
    PrepareIn,
    PrepareOut,
    QuestionActionIn,
    ResearchIn,
    SuggestionActionIn,
    SuggestionResultOut,
)
from backend.app.reminder_job import sync_reminders

router = APIRouter()


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _application_or_404(application_id: str) -> dict:
    application = db.get_application(application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


def _run_or_404(run_id: str) -> dict:
    run = db.get_agent_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


def _item_or_404(item_id: str) -> dict:
    item = db.get_agent_item(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


def _agent_error(exc: jobs_agent.AgentError) -> JSONResponse:
    body: dict = {"detail": exc.detail}
    if exc.needs:
        body["needs"] = exc.needs
    return JSONResponse(status_code=exc.status, content=body)


@router.get("/jobs/agent/status", response_model=AgentStatusOut)
def agent_status() -> dict:
    _gate()
    return {
        "writing": money_ai.writing_configured(),
        "search": agent_web.search_configured(),
        "tracing": agent_tracing.tracing_configured(),
    }


@router.post("/jobs/agent/prepare", response_model=PrepareOut)
def prepare(payload: PrepareIn):
    _gate()
    link = (payload.link or "").strip()
    text = (payload.text or "").strip()
    if bool(link) == bool(text):
        raise HTTPException(status_code=400, detail="Paste either a job link or the job description text.")
    if link:
        try:
            link = agent_web.validate_link(link)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    application = _application_or_404(payload.application_id) if payload.application_id else None
    if not money_ai.writing_configured():
        raise HTTPException(status_code=503, detail=jobs_agent.NOT_SET_UP)
    try:
        return jobs_agent.prepare(link or None, text or None, application)
    except jobs_agent.AgentError as exc:
        return _agent_error(exc)


@router.get("/jobs/applications/{application_id}/agent", response_model=AgentSummaryOut)
def agent_summary(application_id: str) -> dict:
    _gate()
    _application_or_404(application_id)
    profile = db.get_profile()
    running = db.running_agent_run(application_id)
    return {
        "running": jobs_agent.run_out(running) if running else None,
        "runs": [jobs_agent.run_out(run, with_steps=False) for run in db.list_agent_runs(application_id)],
        "items": [jobs_agent.item_out(item, profile) for item in db.list_agent_items(application_id)],
        "suggestions": db.list_agent_suggestions(application_id),
        "questions": [
            {key: question[key] for key in ("id", "application_id", "run_id", "question", "reason", "state", "answer", "asked_at", "answered_at")}
            for question in db.list_agent_questions(application_id)
        ],
        "waiting_count": db.count_waiting_agent_items(application_id),
    }


@router.patch("/jobs/agent/questions/{question_id}", response_model=AgentQuestionOut)
def act_on_question(question_id: str, payload: QuestionActionIn) -> dict:
    _gate()
    question = db.get_agent_question(question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    if question["state"] == "skipped":
        raise HTTPException(status_code=409, detail="This question was skipped.")
    action = (payload.action or "").strip()
    if action == "skip":
        if question["state"] != "waiting":
            raise HTTPException(status_code=409, detail="This question is already answered.")
        saved = db.update_agent_question(question_id, state="skipped")
    elif action == "answer":
        answer = (payload.answer or "").strip()
        if not answer or len(answer) > 1000:
            raise HTTPException(status_code=400, detail="Write an answer, or skip the question.")
        saved = db.update_agent_question(
            question_id, state="answered", answer=answer, answered_at=db.utc_now()
        )
    else:
        raise HTTPException(status_code=400, detail="Choose answer or skip.")
    return {key: saved[key] for key in ("id", "application_id", "run_id", "question", "reason", "state", "answer", "asked_at", "answered_at")}


@router.post("/jobs/applications/{application_id}/agent/research", response_model=AgentRunOut, status_code=202)
def start_research(application_id: str, payload: ResearchIn):
    _gate()
    application = _application_or_404(application_id)
    try:
        run = jobs_agent.start_research(application, payload.resume_id, payload.resume_text)
    except jobs_agent.AgentError as exc:
        return _agent_error(exc)
    saved = db.get_agent_run(run["id"])
    assert saved is not None
    return jobs_agent.run_out(saved)


@router.post(
    "/jobs/applications/{application_id}/agent/interview-prep", response_model=AgentRunOut, status_code=202
)
def start_interview_prep(application_id: str):
    _gate()
    application = _application_or_404(application_id)
    try:
        run = jobs_agent.start_interview_prep(application)
    except jobs_agent.AgentError as exc:
        return _agent_error(exc)
    saved = db.get_agent_run(run["id"])
    assert saved is not None
    return jobs_agent.run_out(saved)


@router.get("/jobs/agent/runs/{run_id}", response_model=AgentRunOut)
def read_run(run_id: str) -> dict:
    _gate()
    return jobs_agent.run_out(_run_or_404(run_id))


@router.post("/jobs/agent/runs/{run_id}/cancel", response_model=AgentRunOut)
def cancel_run(run_id: str) -> dict:
    _gate()
    run = _run_or_404(run_id)
    if run["state"] != "running":
        raise HTTPException(status_code=409, detail="This run is not running.")
    return jobs_agent.run_out(db.update_agent_run(run_id, cancel_requested=True))


@router.patch("/jobs/agent/items/{item_id}", response_model=AgentItemOut)
def act_on_item(item_id: str, payload: ItemActionIn) -> dict:
    _gate()
    item = _item_or_404(item_id)
    action = (payload.action or "").strip()
    if item["state"] == "check_failed" and action != "discard":
        raise HTTPException(status_code=409, detail=item["check_message"] or jobs_agent.CHECK_FAILED)
    if item["state"] not in {"waiting", "check_failed"}:
        raise HTTPException(status_code=409, detail=f"This item is already {item['state']}.")
    stamp = db.utc_now()
    if action == "approve":
        saved = db.update_agent_item(item_id, state="approved", decided_at=stamp)
    elif action == "discard":
        saved = db.update_agent_item(item_id, state="discarded", decided_at=stamp)
    elif action == "edit":
        if item["kind"] not in jobs_agent.EDITABLE_KINDS:
            raise HTTPException(status_code=400, detail="This item has no text to edit.")
        text = (payload.text or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="The text cannot be empty.")
        profile = db.get_profile()
        if item["kind"] == "cover_letter" and not jobs_agent.letter_fits(text, profile):
            raise HTTPException(status_code=400, detail="This letter is too long for one page.")
        saved = db.update_agent_item(item_id, text=text, edited=True)
    else:
        raise HTTPException(status_code=400, detail="Choose approve, edit, or discard.")
    return jobs_agent.item_out(saved, db.get_profile())


def _letter(item_id: str) -> tuple[str, str]:
    item = _item_or_404(item_id)
    if item["kind"] != "cover_letter":
        raise HTTPException(status_code=404, detail="Cover letter not found")
    if item["state"] != "approved":
        raise HTTPException(status_code=409, detail="Approve the cover letter before downloading it.")
    application = db.get_application(item["application_id"])
    name = "Cover letter"
    if application:
        name = f"Cover letter - {application['company']} - {application['position']}"
    name = name.replace('"', "'").replace("/", "-")
    return jobs_agent.letter_file_text(item, db.get_profile()), name


def _download(content: bytes, media_type: str, name: str) -> Response:
    header = f"attachment; filename=\"{name.encode('ascii', 'replace').decode()}\"; filename*=UTF-8''{quote(name)}"
    return Response(content, media_type=media_type, headers={"Content-Disposition": header})


@router.get("/jobs/agent/items/{item_id}/cover-letter.pdf")
def cover_letter_pdf(item_id: str) -> Response:
    _gate()
    text, name = _letter(item_id)
    return _download(jobs_letter.letter_pdf(text), "application/pdf", f"{name}.pdf")


@router.get("/jobs/agent/items/{item_id}/cover-letter.docx")
def cover_letter_docx(item_id: str) -> Response:
    _gate()
    text, name = _letter(item_id)
    return _download(
        jobs_letter.letter_docx(text),
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        f"{name}.docx",
    )


@router.patch("/jobs/agent/suggestions/{suggestion_id}", response_model=SuggestionResultOut)
def act_on_suggestion(suggestion_id: str, payload: SuggestionActionIn) -> dict:
    _gate()
    suggestion = db.get_agent_suggestion(suggestion_id)
    if suggestion is None:
        raise HTTPException(status_code=404, detail="Suggestion not found")
    if suggestion["state"] != "waiting":
        raise HTTPException(status_code=409, detail=f"This suggestion is already {suggestion['state']}.")
    action = (payload.action or "").strip()
    stamp = db.utc_now()
    if action == "dismiss":
        saved = db.update_agent_suggestion(suggestion_id, state="dismissed", decided_at=stamp)
        return {"suggestion": saved, "event": None}
    if action != "approve":
        raise HTTPException(status_code=400, detail="Choose approve or dismiss.")
    application = _application_or_404(suggestion["application_id"])
    company, position = application["company"], application["position"]
    if suggestion["kind"] == "follow_up":
        chosen = (payload.date or suggestion["proposed_on"] or "").strip()
        event_in = EventIn(
            event_type="reminder",
            title=f"Follow up: {position} at {company}",
            date=chosen,
            time="09:00",
            time_zone=local_time_zone(),
            notes="Follow-up suggested by the job agent. Nothing has been sent.",
            company=company,
            role=position,
        )
    else:
        chosen = (payload.date or "").strip()
        event_in = EventIn(
            event_type="interview",
            title=f"Interview: {position} at {company}",
            date=chosen,
            time=(payload.time or "").strip(),
            time_zone=local_time_zone(),
            company=company,
            role=position,
            interviewer=payload.interviewer,
            location_or_link=payload.location_or_link,
        )
    try:
        record = validated_event(event_in)
        event = db.save_event(record)
        sync_reminders(event, None)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    event = db.get_event(event["id"])
    assert event is not None
    saved = db.update_agent_suggestion(
        suggestion_id, state="approved", event_id=event["id"], proposed_on=chosen, decided_at=stamp
    )
    return {"suggestion": saved, "event": event_out(event)}
