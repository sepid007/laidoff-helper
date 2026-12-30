from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    email: str = ""
    password: str = Field(default="", repr=False)


class ConfirmIn(BaseModel):
    token: str = Field(default="", repr=False)
    password: str = Field(default="", repr=False)


class ForgotPasswordIn(BaseModel):
    email: str = ""


class ResetPasswordIn(BaseModel):
    token: str = Field(default="", repr=False)
    password: str = Field(default="", repr=False)


class ProfileIn(BaseModel):
    name: str = ""
    last_employer: str | None = None
    last_day_of_work: str | None = None
    contact_information: str | None = None
    email: str | None = None
    notes: str | None = None
    career_goals: str | None = None
    preferred_locations: str | None = None
    remote_preference: str | None = None
    work_authorization: str | None = None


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
    contact_id: str | None = None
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


class FollowUpCreateIn(BaseModel):
    follow_up_on: str | None = None
    follow_up_choice: str | None = None


class ApplicationIn(BaseModel):
    company: str = ""
    company_address: str | None = None
    position: str = ""
    type_of_work: str | None = None
    job_id: str | None = None
    found_at: str | None = None
    link: str | None = None
    description: str | None = None
    person_contacted: str | None = None
    notes: str | None = None
    status: str = "Saved"
    applied_on: str | None = None
    resume_id: str | None = None
    prepare_run_id: str | None = None


class ApplicationOut(BaseModel):
    id: str
    company: str
    company_address: str | None = None
    position: str
    type_of_work: str | None = None
    job_id: str | None = None
    found_at: str | None = None
    link: str | None = None
    description: str | None = None
    person_contacted: str | None = None
    notes: str | None = None
    status: str
    applied_on: str | None = None
    resume_id: str | None = None
    resume_name: str | None = None
    created_at: str
    updated_at: str


class ApplicationListOut(BaseModel):
    applications: list[ApplicationOut]


class StatusChangeIn(BaseModel):
    status: str = ""
    changed_on: str | None = None


class StatusChangeOut(BaseModel):
    id: str
    status: str
    changed_on: str
    is_start: bool


class CompanyPersonOut(BaseModel):
    id: str
    name: str
    email: str | None = None
    phone: str | None = None
    company: str | None = None
    next_follow_up: str | None = None


class ApplicationDetailOut(ApplicationOut):
    history: list[StatusChangeOut] = []
    people: list[CompanyPersonOut] = []


class ResumeOut(BaseModel):
    id: str
    original_name: str
    content_type: str | None = None
    size_bytes: int
    is_main: bool
    uploaded_at: str
    used_by: int = 0


class ResumeListOut(BaseModel):
    resumes: list[ResumeOut]


class ActivityIn(BaseModel):
    activity_on: str = ""
    company: str | None = None
    company_address: str | None = None
    person_contacted: str | None = None
    type_of_work: str | None = None
    result: str | None = None


class ActivityOut(ActivityIn):
    id: str
    created_at: str
    updated_at: str


class EddRowOut(BaseModel):
    week_start: str
    date: str
    company: str | None = None
    company_address: str | None = None
    person_contacted: str | None = None
    type_of_work: str | None = None
    result: str | None = None
    missing: list[str] = []
    source: str
    source_id: str


class EddWeekOut(BaseModel):
    week_start: str
    week_end: str
    rows: list[EddRowOut] = []


class EddRecordOut(BaseModel):
    weeks: list[EddWeekOut]


class CertificationIn(BaseModel):
    enabled: bool = False
    first_on: str | None = None


class CertificationOut(BaseModel):
    enabled: bool
    first_on: str | None = None
    upcoming: list[str] = []
    myedd_url: str


class AgentStatusOut(BaseModel):
    writing: bool
    search: bool
    tracing: bool = False
    search_provider: str = "tavily"
    search_providers: list[str] = ["tavily"]


class SearchProviderIn(BaseModel):
    provider: str


class AgentStepOut(BaseModel):
    id: int
    at: str
    kind: str
    section: str | None = None
    detail: str
    link: str | None = None
    action: str | None = None
    input: str | None = None
    reason: str | None = None
    outcome: str | None = None


class AgentRunOut(BaseModel):
    id: str
    application_id: str | None = None
    kind: str
    state: str
    input_link: str | None = None
    resume_id: str | None = None
    resume_name: str | None = None
    incomplete: list[str] = []
    searches_used: int
    max_searches: int
    max_actions: int = 60
    research_mode: str | None = None
    agent_failure: str | None = None
    finish_reason: str | None = None
    actions_used: int = 0
    error: str | None = None
    started_at: str
    ended_at: str | None = None
    steps: list[AgentStepOut] = []


class PrepareIn(BaseModel):
    link: str | None = None
    text: str | None = None
    application_id: str | None = None
    safety_confirmed: bool = False


class PreparedFieldOut(BaseModel):
    value: str | None = None
    found: bool


class FieldDifferenceOut(BaseModel):
    field: str
    saved: str | None = None
    prepared: str | None = None


class PrepareOut(BaseModel):
    run: AgentRunOut
    fields: dict[str, PreparedFieldOut] = {}
    link_unreadable: bool = False
    message: str | None = None
    differences: list[FieldDifferenceOut] = []


class ResearchIn(BaseModel):
    resume_id: str | None = None
    resume_text: str | None = None
    safety_confirmed: bool = False


class InterviewPrepIn(BaseModel):
    safety_confirmed: bool = False
    use_current_files: bool = False


class DraftReviewChangeOut(BaseModel):
    before: str = ""
    after: str = ""
    reason: str = ""


class DraftReviewRejectOut(BaseModel):
    find: str = ""
    replace: str = ""
    reason: str = ""
    issue: str = ""
    fact: str | None = None
    note: str | None = None


class DraftReviewOut(BaseModel):
    status: str
    message: str = ""
    first_draft: str = ""
    rejected_edits: list[DraftReviewRejectOut] = []
    changes: list[DraftReviewChangeOut] = []
    copied_stretches: list[str] = []
    new_fact_warnings: list[str] = []


class AgentItemOut(BaseModel):
    id: str
    application_id: str
    run_id: str
    kind: str
    state: str
    payload: dict = {}
    text: str | None = None
    edited: bool = False
    person_id: str | None = None
    person_name: str | None = None
    resume_id: str | None = None
    resume_name: str | None = None
    check_message: str | None = None
    created_at: str
    decided_at: str | None = None


class AgentSuggestionOut(BaseModel):
    id: str
    application_id: str
    status_change_id: str | None = None
    kind: str
    proposed_on: str | None = None
    note: str | None = None
    state: str
    event_id: str | None = None
    created_at: str
    decided_at: str | None = None


class AgentQuestionOut(BaseModel):
    id: str
    application_id: str
    run_id: str
    question: str
    reason: str | None = None
    state: str
    answer: str | None = None
    asked_at: str
    answered_at: str | None = None


class QuestionActionIn(BaseModel):
    action: str = ""
    answer: str | None = None


class AgentSummaryOut(BaseModel):
    running: AgentRunOut | None = None
    runs: list[AgentRunOut] = []
    items: list[AgentItemOut] = []
    suggestions: list[AgentSuggestionOut] = []
    questions: list[AgentQuestionOut] = []
    waiting_count: int = 0
    fit: dict = {"available": False}
    fit_checks: dict | None = None
    applied_copy: dict = {"available": False}
    followups: list[AgentSuggestionOut] = []
    instruction_lines: list[str] = []
    used_applied_copy: bool = False
    saved_resume_missing: bool = False


class ItemActionIn(BaseModel):
    action: str = ""
    text: str | None = None


class SuggestionActionIn(BaseModel):
    action: str = ""
    date: str | None = None
    time: str | None = None
    interviewer: str | None = None
    location_or_link: str | None = None


class SuggestionResultOut(BaseModel):
    suggestion: AgentSuggestionOut
    event: EventOut | None = None
