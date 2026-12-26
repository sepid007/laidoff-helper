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


class MoneySettingsIn(BaseModel):
    savings: float | None = None
    week_count: int | None = None


class SeveranceIn(BaseModel):
    amount: float
    pay_date: str = ""


class UnemploymentIn(BaseModel):
    weekly_amount: float
    start_date: str = ""
    end_date: str = ""


class IncomeIn(BaseModel):
    amount: float
    arrives_on: str = ""


class BillIn(BaseModel):
    amount: float
    due_date: str = ""
    frequency: str = ""
    lender: str = ""
    priority: str = ""


class SpendingIn(BaseModel):
    category: str = ""
    name: str = ""
    amount: float
    frequency: str = ""
    paid_on: str = ""
    can_cut: bool = False
    counts_in_runway: bool = False


class WhatIfIn(BaseModel):
    bill_id: str = ""
    action: str = ""
    amount: float | None = None
    due_date: str | None = None
    frequency: str | None = None
    lender: str | None = None
    priority: str | None = None


class RunwayIn(BaseModel):
    what_if: list[WhatIfIn] = []


class SuggestionRequest(BaseModel):
    source: str = ""
    document_id: str = ""


class SuggestionConfirm(BaseModel):
    target: str = ""
    amount: float
    pay_date: str | None = None
    arrives_on: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    due_date: str | None = None
    frequency: str | None = None
    lender: str | None = None
    priority: str | None = None
    category: str | None = None
    name: str | None = None
    paid_on: str | None = None
    can_cut: bool = False
    counts_in_runway: bool = False


class HardshipIn(BaseModel):
    bill_id: str = ""
    reason: str = ""
    request_kind: str = ""
    duration: str = ""


class HardshipEdit(BaseModel):
    body: str = ""


class PersonIn(BaseModel):
    name: str = ""
    email: str | None = None
    phone: str | None = None
    company: str | None = None
    how_known: str | None = None
    notes: str | None = None


class PersonOut(PersonIn):
    id: str
    created_at: str
    updated_at: str
    last_contacted: str | None = None
    how: str | None = None
    result: str | None = None
    next_follow_up: str | None = None


class PersonListOut(BaseModel):
    people: list[PersonOut]


class ContactIn(BaseModel):
    contacted_on: str | None = None
    how: str = ""
    result: str = ""
    notes: str | None = None
    follow_up: bool = False
    follow_up_on: str | None = None
    follow_up_choice: str | None = None


class ContactOut(BaseModel):
    id: str
    person_id: str
    contacted_on: str
    how: str
    result: str
    notes: str | None = None
    follow_up_requested: bool
    created_at: str
    updated_at: str


class FollowUpOut(BaseModel):
    id: str
    person_id: str
    contact_id: str
    follow_up_on: str
    status: str
    event_id: str | None = None
    created_at: str
    updated_at: str


class PersonDetailOut(PersonOut):
    contacts: list[ContactOut] = []
    follow_up: FollowUpOut | None = None


class ContactSaveOut(BaseModel):
    contact: ContactOut
    follow_up: FollowUpOut | None = None


class FollowUpMoveIn(BaseModel):
    follow_up_on: str = ""
