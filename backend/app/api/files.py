from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from backend.app import db
from backend.app.models import FileListOut, FileOut

router = APIRouter()


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/files", response_model=FileListOut)
def read_files() -> dict:
    _gate()
    return {"files": db.list_files()}


@router.post("/files", response_model=FileOut, status_code=201)
async def upload_file(file: UploadFile = File(...)) -> dict:
    _gate()
    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()
    if not original_name or extension not in db.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="That file could not be added. Use a PDF, image, or common document.",
        )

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

    file_id = uuid4().hex
    record = {
        "id": file_id,
        "original_name": original_name,
        "stored_name": f"{file_id}{extension}",
        "content_type": file.content_type,
        "size_bytes": len(content),
        "uploaded_at": db.utc_now(),
    }
    return db.insert_file(record, content)


@router.get("/files/{file_id}")
def download_file(file_id: str) -> FileResponse:
    _gate()
    record = db.get_file(file_id)
    if record is None:
        raise HTTPException(status_code=404, detail="File not found")
    path = db.uploads_dir() / record["stored_name"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path,
        media_type=record.get("content_type") or "application/octet-stream",
        filename=record["original_name"],
    )


@router.delete("/files/{file_id}", status_code=204)
def remove_file(file_id: str) -> None:
    _gate()
    if not db.delete_file(file_id):
        raise HTTPException(status_code=404, detail="File not found")
