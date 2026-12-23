from fastapi import APIRouter, HTTPException

from backend.app import db
from backend.app.models import ChecklistOut, NoteCreate, TaskCreate, TaskOut, TaskPatch

router = APIRouter()


def _gate() -> None:
    try:
        db.require_profile()
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/checklist", response_model=ChecklistOut)
def read_checklist() -> dict:
    _gate()
    return {"tasks": db.list_tasks()}


@router.post("/checklist/tasks", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate) -> dict:
    _gate()
    try:
        return db.add_task(payload.title)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/checklist/tasks/{task_id}", response_model=TaskOut)
def patch_task(task_id: str, payload: TaskPatch) -> dict:
    _gate()
    try:
        task = db.update_task_status(task_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/checklist/tasks/{task_id}", status_code=204)
def remove_task(task_id: str) -> None:
    _gate()
    result = db.delete_task(task_id)
    if result == "missing":
        raise HTTPException(status_code=404, detail="Task not found")
    if result == "default":
        raise HTTPException(status_code=400, detail="Default tasks cannot be removed")
    if result == "done":
        raise HTTPException(status_code=400, detail="A done task cannot be removed")


@router.post("/checklist/tasks/{task_id}/notes", response_model=TaskOut, status_code=201)
def create_note(task_id: str, payload: NoteCreate) -> dict:
    _gate()
    try:
        task = db.append_note(task_id, payload.body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
