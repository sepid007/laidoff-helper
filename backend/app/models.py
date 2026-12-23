from pydantic import BaseModel, Field


class ProfileIn(BaseModel):
    name: str = ""
    last_employer: str | None = None
    last_day_of_work: str | None = None
    contact_information: str | None = None
    email: str | None = None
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
    local_today: str | None = None


class JournalOut(BaseModel):
    entry_date: str
    body: str
    word_count: int
    updated_at: str


class JournalListOut(BaseModel):
    journals: list[JournalOut]


class EventIn(BaseModel):
    event_type: str = ""
    title: str = ""
    date: str = ""
    time: str = ""
    time_zone: str = ""
    notes: str | None = None
    contact_name: str | None = None
    contact_phone_or_link: str | None = None
    company: str | None = None
    role: str | None = None
    interviewer: str | None = None
    location_or_link: str | None = None
    reminders: list[str] | None = None


class ReminderOut(BaseModel):
    id: str
    event_id: str
    offset: str
    send_at_utc: str
    status: str
    sent_at: str | None = None


class EventOut(BaseModel):
    id: str
    event_type: str
    title: str
    date: str
    time: str
    starts_at_utc: str
    time_zone: str
    notes: str | None = None
    contact_name: str | None = None
    contact_phone_or_link: str | None = None
    company: str | None = None
    role: str | None = None
    interviewer: str | None = None
    location_or_link: str | None = None
    reminders: list[ReminderOut] = []


class EventListOut(BaseModel):
    events: list[EventOut]


class FailedReminderOut(BaseModel):
    id: str
    event_id: str
    title: str
    offset: str
    send_at_utc: str
    status: str


class FailedReminderListOut(BaseModel):
    reminders: list[FailedReminderOut]
