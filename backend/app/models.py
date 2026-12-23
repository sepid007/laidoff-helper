from pydantic import BaseModel, Field


class ProfileIn(BaseModel):
    name: str = ""
    last_employer: str | None = None
    last_day_of_work: str | None = None
    contact_information: str | None = None
    notes: str | None = None


class ProfileOut(ProfileIn):
    updated_at: str


class FileOut(BaseModel):
    id: str
    original_name: str
    content_type: str | None = None
    size_bytes: int
    uploaded_at: str


class FileListOut(BaseModel):
    files: list[FileOut]


class TaskCreate(BaseModel):
    title: str = ""


class TaskPatch(BaseModel):
    status: str = Field(...)


class NoteCreate(BaseModel):
    body: str = ""


class NoteOut(BaseModel):
    id: int
    body: str
    created_at: str


class TaskOut(BaseModel):
    id: str
    title: str
    status: str
    origin: str
    updated_at: str
    notes: list[NoteOut] = []


class ChecklistOut(BaseModel):
    tasks: list[TaskOut]


class JournalPassword(BaseModel):
    password: str = ""


class JournalStatusOut(BaseModel):
    configured: bool


class JournalTokenOut(BaseModel):
    token: str


class JournalIn(BaseModel):
    body: str = ""


class JournalOut(BaseModel):
    entry_date: str
    body: str
    word_count: int
    updated_at: str


class JournalListOut(BaseModel):
    journals: list[JournalOut]
