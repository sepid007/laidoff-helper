from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response

from backend.app import db, jobs_agent, jobs_pdf, jobs_record, resume_delete, resume_files
from backend.app.api.events import to_utc
from backend.app.api.people import local_time_zone
from backend.app.emailer import MYEDD_URL
from backend.app.models import (
    ActivityIn,
    ActivityOut,
    ApplicationDetailOut,
    ApplicationIn,
    ApplicationListOut,
    ApplicationOut,
    CertificationIn,
    CertificationOut,
    EddRecordOut,
    ResumeListOut,
    ResumeOut,
    StatusChangeIn,
)
from backend.app.reminder_job import sync_reminders

router = APIRouter()

CERTIFICATION_TITLE = "Certify for unemployment benefits"
CERTIFICATION_COUNT = 26
CERTIFICATION_EVERY_DAYS = 14


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _today() -> date:
    return date.fromisoformat(db.local_today())


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _day(value: str | None, label: str) -> date:
    try:
        return date.fromisoformat((value or "").strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"{label} must use YYYY-MM-DD") from exc


def _past_or_today(value: str | None, label: str) -> str:
    parsed = _day(value, label)
    if parsed > _today():
        raise HTTPException(status_code=400, detail=f"{label} cannot be in the future")
    return parsed.isoformat()


def _application_or_404(application_id: str) -> dict:
    application = db.get_application(application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


def _company_people(company: str) -> list[dict]:
    key = db.normalize_key(company)
    people = []
    for person in db.list_people():
        if not key or db.normalize_key(person.get("company")) != key:
            continue
        follow_up = db.open_follow_up(person["id"])
        people.append(
            {
                "id": person["id"],
                "name": person["name"],
                "email": person.get("email"),
                "phone": person.get("phone"),
                "company": person.get("company"),
                "next_follow_up": follow_up["follow_up_on"] if follow_up else None,
            }
        )
    people.sort(key=lambda person: person["name"].casefold())
    return people


def _detail(application: dict) -> dict:
    return {
        **application,
        "history": db.list_status_changes(application["id"]),
        "people": _company_people(application["company"]),
    }


def _validated_fields(payload: ApplicationIn, existing: dict | None, exclude_id: str | None) -> dict:
    sent = payload.model_fields_set
    fields = {}
    for name in (
        "company",
        "company_address",
        "position",
        "type_of_work",
        "job_id",
        "found_at",
        "link",
        "description",
        "person_contacted",
        "notes",
        "resume_id",
    ):
        if existing is not None and name not in sent:
            fields[name] = existing.get(name)
        else:
            fields[name] = getattr(payload, name)
    fields["company"] = (fields["company"] or "").strip()
    fields["position"] = (fields["position"] or "").strip()
    if not fields["company"]:
        raise HTTPException(status_code=400, detail="Company is required")
    if not fields["position"]:
        raise HTTPException(status_code=400, detail="Position is required")
    if fields["resume_id"] and db.get_resume(fields["resume_id"]) is None:
        raise HTTPException(status_code=400, detail="That resume version was not found")
    existing_pair = db.application_conflict(fields["company"], fields["position"], exclude_id)
    if existing_pair:
        raise HTTPException(
            status_code=409,
            detail=f"An application for {existing_pair['position']} at {existing_pair['company']} already exists.",
        )
    return fields


@router.get("/jobs/applications", response_model=ApplicationListOut)
def list_applications() -> dict:
    _gate()
    return {"applications": db.list_applications()}


@router.post("/jobs/applications", response_model=ApplicationOut, status_code=201)
def create_application(payload: ApplicationIn) -> dict:
    _gate()
    status = payload.status.strip() if payload.status else "Saved"
    if status not in db.JOB_STATUSES:
        raise HTTPException(status_code=400, detail="Status is not valid")
    fields = _validated_fields(payload, None, None)
    if status == "Saved":
        applied_on = None
        start_on = _today().isoformat()
    else:
        applied_on = (
            _past_or_today(payload.applied_on, "Date applied") if payload.applied_on else _today().isoformat()
        )
        start_on = applied_on
    saved = db.save_application({**fields, "status": status, "applied_on": applied_on})
    change = db.add_status_change(saved["id"], status, start_on, is_start=status != "Saved")
    jobs_agent.link_prepare_run(payload.prepare_run_id, saved["id"])
    jobs_agent.suggest_for_change(saved, change)
    return saved


@router.get("/jobs/applications/{application_id}", response_model=ApplicationDetailOut)
def read_application(application_id: str) -> dict:
    _gate()
    return _detail(_application_or_404(application_id))


@router.put("/jobs/applications/{application_id}", response_model=ApplicationOut)
def update_application(application_id: str, payload: ApplicationIn) -> dict:
    _gate()
    existing = _application_or_404(application_id)
    fields = _validated_fields(payload, existing, application_id)
    applied_on = existing["applied_on"]
    started = db.has_start_change(application_id)
    if started and "applied_on" in payload.model_fields_set:
        if not (payload.applied_on or "").strip():
            raise HTTPException(status_code=400, detail="Date applied is required once you have applied")
        applied_on = _past_or_today(payload.applied_on, "Date applied")
    saved = db.save_application(
        {"id": application_id, **fields, "status": existing["status"], "applied_on": applied_on}
    )
    if started and applied_on != existing["applied_on"]:
        db.move_start_change(application_id, applied_on)
    jobs_agent.link_prepare_run(payload.prepare_run_id, application_id)
    return saved


@router.post("/jobs/applications/{application_id}/status", response_model=ApplicationDetailOut)
def change_status(application_id: str, payload: StatusChangeIn) -> dict:
    _gate()
    application = _application_or_404(application_id)
    status = (payload.status or "").strip()
    if status not in db.JOB_STATUSES:
        raise HTTPException(status_code=400, detail="Status is not valid")
    if status == application["status"]:
        raise HTTPException(status_code=400, detail=f"The status is already {status}")
    changed_on = (
        _past_or_today(payload.changed_on, "The status date") if payload.changed_on else _today().isoformat()
    )
    is_start = status != "Saved" and not db.has_start_change(application_id)
    change = db.add_status_change(application_id, status, changed_on, is_start=is_start)
    saved = db.save_application(
        {
            **application,
            "status": status,
            "applied_on": changed_on if is_start else application["applied_on"],
        }
    )
    jobs_agent.suggest_for_change(saved, change)
    return _detail(saved)


@router.delete("/jobs/applications/{application_id}")
def remove_application(application_id: str) -> dict:
    _gate()
    application = _application_or_404(application_id)
    if application["status"] != "Saved":
        raise HTTPException(
            status_code=409,
            detail="This application is on your EDD record, so it cannot be deleted. Only Saved jobs can be deleted.",
        )
    db.delete_application(application_id)
    return {"ok": True}


@router.get("/jobs/resumes", response_model=ResumeListOut)
def list_resumes() -> dict:
    _gate()
    return {"resumes": db.list_resumes()}


@router.post("/jobs/resumes", response_model=ResumeOut, status_code=201)
async def upload_resume(file: UploadFile = File(...)) -> dict:
    _gate()
    original_name = resume_files.safe_original_name(file.filename)
    extension = Path(original_name).suffix.lower()
    if not original_name:
        raise HTTPException(status_code=400, detail=resume_files.UNSAFE_NAME_MESSAGE)
    if extension not in resume_files.RESUME_EXTENSIONS:
        raise HTTPException(status_code=400, detail=resume_files.READABLE_TYPES_MESSAGE)
    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=400,
            detail="That file could not be added because it is empty or unreadable.",
        )
    if len(content) > db.MAX_FILE_BYTES:
        raise HTTPException(
            status_code=400,
            detail="That file could not be added because it is larger than 10 MB.",
        )
    if not resume_files.signature_matches(extension, content):
        raise HTTPException(status_code=400, detail=resume_files.SIGNATURE_MESSAGE)
    resume_id = uuid4().hex
    saved = db.insert_resume(
        {
            "id": resume_id,
            "original_name": original_name,
            "stored_name": resume_files.stored_resume_name(resume_id, extension),
            "content_type": resume_files.resume_media_type(extension),
            "size_bytes": len(content),
            "uploaded_at": db.utc_now(),
        },
        content,
    )
    return {**saved, "used_by": 0}


def _resume_or_404(resume_id: str) -> dict:
    record = db.get_resume(resume_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return record


@router.get("/jobs/resumes/{resume_id}")
def download_resume(resume_id: str) -> FileResponse:
    _gate()
    record = _resume_or_404(resume_id)
    path = db.uploads_dir() / record["stored_name"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="Resume not found")
    return FileResponse(
        path,
        media_type=record.get("content_type") or "application/octet-stream",
        filename=record["original_name"],
    )


@router.post("/jobs/resumes/{resume_id}/main")
def make_main_resume(resume_id: str) -> dict:
    _gate()
    _resume_or_404(resume_id)
    db.set_main_resume(resume_id)
    return {"ok": True}


@router.get("/jobs/resumes/{resume_id}/delete-preview")
def resume_delete_preview(resume_id: str) -> dict:
    _gate()
    record = _resume_or_404(resume_id)
    return resume_delete.resume_copies(record)


@router.delete("/jobs/resumes/{resume_id}")
def remove_resume(resume_id: str, copies: str | None = Query(default=None)) -> dict:
    _gate()
    record = _resume_or_404(resume_id)
    preview = resume_delete.resume_copies(record)
    has_copies = bool(preview["pasted_text"] or preview["drafts"] or preview["applied_copies"])
    if has_copies and copies not in {"delete", "keep"}:
        raise HTTPException(
            status_code=409,
            detail="This resume text is also stored elsewhere. Choose whether to delete those copies or keep the Applied copies.",
        )
    if copies == "keep" and not preview["applied_copies"] and has_copies:
        copies = "delete"
    resume_delete.delete_resume_copies(record, keep_applied_copies=copies == "keep")
    return {"ok": True}


def _activity_fields(payload: ActivityIn) -> dict:
    if not (payload.activity_on or "").strip():
        raise HTTPException(status_code=400, detail="Date is required")
    return {
        "activity_on": _past_or_today(payload.activity_on, "Date"),
        "company": payload.company,
        "company_address": payload.company_address,
        "person_contacted": payload.person_contacted,
        "type_of_work": payload.type_of_work,
        "result": payload.result,
    }


@router.post("/jobs/activities", response_model=ActivityOut, status_code=201)
def create_activity(payload: ActivityIn) -> dict:
    _gate()
    return db.save_activity(_activity_fields(payload))


@router.put("/jobs/activities/{activity_id}", response_model=ActivityOut)
def update_activity(activity_id: str, payload: ActivityIn) -> dict:
    _gate()
    if db.get_activity(activity_id) is None:
        raise HTTPException(status_code=404, detail="Activity not found")
    return db.save_activity({"id": activity_id, **_activity_fields(payload)})


@router.delete("/jobs/activities/{activity_id}")
def remove_activity(activity_id: str) -> dict:
    _gate()
    if not db.delete_activity(activity_id):
        raise HTTPException(status_code=404, detail="Activity not found")
    return {"ok": True}


@router.get("/jobs/edd", response_model=EddRecordOut)
def read_edd_record() -> dict:
    _gate()
    return {"weeks": jobs_record.record_weeks(_today())}


def _export_weeks(weeks: list[str]) -> list[dict]:
    try:
        starts = jobs_record.parse_weeks(weeks)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return jobs_record.chosen_weeks(starts)


def _attachment(name: str) -> dict:
    return {"Content-Disposition": f'attachment; filename="{name}"'}


@router.get("/jobs/edd/export.csv")
def export_csv(weeks: list[str] = Query(default=[])) -> Response:
    _gate()
    content = jobs_record.to_csv(_export_weeks(weeks))
    return Response(
        content,
        media_type="text/csv; charset=utf-8",
        headers=_attachment("work-search-record.csv"),
    )


@router.get("/jobs/edd/export.pdf")
def export_pdf(weeks: list[str] = Query(default=[])) -> Response:
    _gate()
    content = jobs_pdf.render(_export_weeks(weeks))
    return Response(content, media_type="application/pdf", headers=_attachment("work-search-record.pdf"))


def _start_of(event: dict) -> datetime:
    instant = datetime.fromisoformat(event["starts_at_utc"])
    return instant if instant.tzinfo else instant.replace(tzinfo=timezone.utc)


def _upcoming_certification_events() -> list[dict]:
    now = now_utc()
    return [event for event in db.list_certification_events() if _start_of(event) >= now]


def _certification_out() -> dict:
    setting = db.get_certification()
    upcoming = (
        [event["occurs_on"] for event in _upcoming_certification_events()] if setting["enabled"] else []
    )
    return {
        "enabled": setting["enabled"],
        "first_on": setting["first_on"],
        "upcoming": upcoming,
        "myedd_url": MYEDD_URL,
    }


def _remove_upcoming_certification_events() -> None:
    for event in _upcoming_certification_events():
        db.delete_event(event["event_id"])


def _add_certification_events(first_on: date) -> None:
    time_zone = local_time_zone()
    for index in range(CERTIFICATION_COUNT):
        occurs_on = (first_on + timedelta(days=CERTIFICATION_EVERY_DAYS * index)).isoformat()
        saved = db.save_event(
            {
                "event_type": "reminder",
                "title": CERTIFICATION_TITLE,
                "starts_at_utc": to_utc(occurs_on, "09:00", time_zone),
                "time_zone": time_zone,
                "notes": f"Open myEDD to certify: {MYEDD_URL}",
                "contact_name": None,
                "contact_phone_or_link": None,
                "company": None,
                "role": None,
                "interviewer": None,
                "location_or_link": MYEDD_URL,
            }
        )
        sync_reminders(saved, ["1_hour"])
        db.add_certification_event(saved["id"], occurs_on)


@router.get("/jobs/certification", response_model=CertificationOut)
def read_certification() -> dict:
    _gate()
    return _certification_out()


@router.put("/jobs/certification", response_model=CertificationOut)
def update_certification(payload: CertificationIn) -> dict:
    _gate()
    current = db.get_certification()
    if not payload.enabled:
        _remove_upcoming_certification_events()
        db.save_certification(False, current["first_on"])
        return _certification_out()
    if not (payload.first_on or "").strip():
        raise HTTPException(status_code=400, detail="Choose the first certification date")
    first_on = _day(payload.first_on, "First certification date")
    if current["enabled"] and current["first_on"] == first_on.isoformat():
        return _certification_out()
    if first_on < _today():
        raise HTTPException(status_code=400, detail="The first certification date must be today or later")
    _remove_upcoming_certification_events()
    _add_certification_events(first_on)
    db.save_certification(True, first_on.isoformat())
    return _certification_out()
