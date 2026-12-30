import hmac
import secrets
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from fastapi import APIRouter, Header, HTTPException, Response

from backend.app import db
from backend.app.current_user import require_current
from backend.app.journal_crypto import decrypt, derive_key, encrypt, new_salt, verifier
from backend.app.models import JournalIn, JournalListOut, JournalOut, JournalPassword, JournalStatusOut, JournalTokenOut

router = APIRouter()


@dataclass(frozen=True)
class Unlocked:
    user_id: str
    session: str | None
    key: bytes = field(repr=False)


_sessions: dict[str, Unlocked] = {}
MAX_WORDS = 1000


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _key_for(token: str | None) -> bytes:
    user = require_current()
    unlocked = _sessions.get(token or "")
    if unlocked is None or (unlocked.user_id, unlocked.session) != (user.user_id, user.session):
        raise HTTPException(status_code=401, detail="Journals are locked")
    return unlocked.key


def _open_session(key: bytes) -> str:
    token = secrets.token_urlsafe(32)
    user = require_current()
    _sessions[token] = Unlocked(user.user_id, user.session, key)
    return token


def _lock(matches: Callable[[Unlocked], bool]) -> None:
    for token in [token for token, unlocked in list(_sessions.items()) if matches(unlocked)]:
        _sessions.pop(token, None)


def lock_for_session(session: str) -> None:
    _lock(lambda unlocked: unlocked.session == session)


def _word_count(body: str) -> int:
    return len(body.split())


def _parse_date(value: str) -> date | None:
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None
    if parsed.isoformat() != value:
        return None
    return parsed


def _assigned_date(updated_at: str) -> str:
    try:
        saved = datetime.fromisoformat(updated_at)
    except ValueError:
        return date.today().isoformat()
    return saved.astimezone().date().isoformat()


@router.get("/journals/status", response_model=JournalStatusOut)
def journal_status() -> dict:
    _gate()
    return {"configured": db.get_journal_lock() is not None}


@router.post("/journals/setup", response_model=JournalTokenOut, status_code=201)
def setup_journals(payload: JournalPassword) -> dict:
    _gate()
    password = payload.password
    if not password.strip():
        raise HTTPException(status_code=400, detail="Journal password is required")
    if db.get_journal_lock() is not None:
        raise HTTPException(status_code=409, detail="A journal password is already set")
    salt = new_salt()
    key = derive_key(password, salt)
    db.create_journal_lock(salt.hex(), verifier(key).hex())
    return {"token": _open_session(key)}


@router.post("/journals/unlock", response_model=JournalTokenOut)
def unlock_journals(payload: JournalPassword) -> dict:
    _gate()
    lock = db.get_journal_lock()
    if lock is None:
        raise HTTPException(status_code=400, detail="Set a journal password first")
    key = derive_key(payload.password, bytes.fromhex(lock["salt"]))
    if not hmac.compare_digest(verifier(key), bytes.fromhex(lock["verifier"])):
        raise HTTPException(status_code=401, detail="Incorrect journal password")
    return {"token": _open_session(key)}


@router.get("/journals", response_model=JournalListOut)
def list_journals(x_journal_token: str | None = Header(default=None)) -> dict:
    _gate()
    key = _key_for(x_journal_token)
    journals = []
    for row in db.list_journal_rows():
        body = decrypt(key, row["entry_date"], row["ciphertext"], row["nonce"], row["tag"])
        entry_date = row["entry_date"]
        if _parse_date(entry_date) is None:
            assigned_day = date.fromisoformat(_assigned_date(row["updated_at"]))
            existing = {item["entry_date"] for item in db.list_journal_rows()}
            while assigned_day.isoformat() in existing:
                assigned_day -= timedelta(days=1)
            assigned = assigned_day.isoformat()
            ciphertext, nonce, tag = encrypt(key, assigned, body)
            db.delete_journal_row(entry_date)
            db.save_journal_row(
                {
                    "entry_date": assigned,
                    "ciphertext": ciphertext,
                    "nonce": nonce,
                    "tag": tag,
                    "word_count": row["word_count"],
                    "updated_at": row["updated_at"],
                }
            )
            entry_date = assigned
        journals.append(
            {
                "entry_date": entry_date,
                "body": body,
                "word_count": row["word_count"],
                "updated_at": row["updated_at"],
            }
        )
    journals.sort(key=lambda item: item["entry_date"], reverse=True)
    return {"journals": journals}


@router.put("/journals/{entry_date}", response_model=JournalOut)
def save_journal(
    entry_date: str,
    payload: JournalIn,
    x_journal_token: str | None = Header(default=None),
) -> dict:
    _gate()
    key = _key_for(x_journal_token)
    parsed = _parse_date(entry_date)
    if parsed is None:
        raise HTTPException(status_code=400, detail="Journal date must use YYYY-MM-DD")
    local_today = date.today()
    if payload.local_today is not None:
        parsed_today = _parse_date(payload.local_today)
        if parsed_today is None:
            raise HTTPException(status_code=400, detail="Local today must use YYYY-MM-DD")
        local_today = parsed_today
    if parsed > local_today:
        raise HTTPException(status_code=400, detail="Journals cannot be written for a future date.")
    body = payload.body
    if not body.strip():
        db.delete_journal_row(entry_date)
        return Response(status_code=204)
    count = _word_count(body)
    if count > MAX_WORDS:
        raise HTTPException(status_code=400, detail="A journal can have up to 1,000 words.")
    ciphertext, nonce, tag = encrypt(key, entry_date, body)
    now = db.utc_now()
    db.save_journal_row(
        {
            "entry_date": entry_date,
            "ciphertext": ciphertext,
            "nonce": nonce,
            "tag": tag,
            "word_count": count,
            "updated_at": now,
        }
    )
    return {
        "entry_date": entry_date,
        "body": body,
        "word_count": count,
        "updated_at": now,
    }


@router.delete("/journals/{entry_date}", status_code=204)
def delete_journal(entry_date: str, x_journal_token: str | None = Header(default=None)) -> Response:
    _gate()
    _key_for(x_journal_token)
    if _parse_date(entry_date) is None:
        raise HTTPException(status_code=400, detail="Journal date must use YYYY-MM-DD")
    db.delete_journal_row(entry_date)
    return Response(status_code=204)


@router.post("/journals/reset", status_code=204)
def reset_journals() -> None:
    _gate()
    db.reset_journals()
    user = require_current()
    _lock(lambda unlocked: unlocked.user_id == user.user_id)
