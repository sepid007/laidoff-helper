from fastapi import APIRouter, HTTPException

from backend.app import db
from backend.app.models import ProfileIn, ProfileOut

router = APIRouter()


@router.get("/profile", response_model=ProfileOut)
def read_profile() -> dict:
    profile = db.get_profile()
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("/profile", response_model=ProfileOut)
def upsert_profile(payload: ProfileIn) -> dict:
    try:
        return db.save_profile(payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
