import hmac
import secrets
from datetime import datetime

from fastapi import APIRouter, Header, HTTPException

from backend.app import db
from backend.app.journal_crypto import decrypt, derive_key, encrypt, new_salt, verifier
from backend.app.models import JournalIn, JournalListOut, JournalOut, JournalPassword, JournalStatusOut, JournalTokenOut

router = APIRouter()

_sessions: dict[str, bytes] = {}
MAX_WORDS = 1000


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


def _key_for(token: str | None) -> bytes:
    if not token or token not in _sessions:
        raise HTTPException(status_code=401, detail="Journals are locked")
    return _sessions[token]


def _open_session(key: bytes) -> str:
    token = secrets.token_urlsafe(32)
    _sessions[token] = key
    return token


def _word_count(body: str) -> int:
    return len(body.split())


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
        journals.append(
            {
                "entry_date": row["entry_date"],
                "body": decrypt(key, row["entry_date"], row["ciphertext"], row["nonce"], row["tag"]),
                "word_count": row["word_count"],
                "updated_at": row["updated_at"],
            }
        )
    return {"journals": journals}


@router.put("/journals/{entry_date}", response_model=JournalOut)
def save_journal(
    entry_date: str,
    payload: JournalIn,
    x_journal_token: str | None = Header(default=None),
) -> dict:
    _gate()
    key = _key_for(x_journal_token)
    try:
        datetime.strptime(entry_date, "%Y-%m-%d")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Journal date must use YYYY-MM-DD") from exc
    body = payload.body.strip()
    if not body:
        raise HTTPException(status_code=400, detail="Journal text is required")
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


@router.post("/journals/reset", status_code=204)
def reset_journals() -> None:
    _gate()
    db.reset_journals()
    _sessions.clear()
