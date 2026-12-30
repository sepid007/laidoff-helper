export type Profile = {
  name: string;
  last_employer?: string | null;
  last_day_of_work?: string | null;
  contact_information?: string | null;
  notes?: string | null;
  email?: string | null;
  career_goals?: string | null;
  preferred_locations?: string | null;
  remote_preference?: string | null;
  work_authorization?: string | null;
  updated_at?: string;
};

export type TerminationFile = {
  id: string;
  original_name: string;
  content_type?: string | null;
  size_bytes: number;
  uploaded_at: string;
};

export type TaskNote = {
  id: number;
  body: string;
  created_at: string;
};

export type ChecklistTask = {
  id: string;
  title: string;
  status: "not_started" | "in_progress" | "done";
  origin: "default" | "custom";
  updated_at: string;
  notes: TaskNote[];
};

export type Session = {
  signed_in: boolean;
  email_enabled: boolean;
  email?: string;
  is_demo?: boolean;
};

const SESSION_ENDED = "Log in to continue.";
let onSessionEnded: () => void = () => undefined;

export function setSessionEndedHandler(handler: () => void) {
  onSessionEnded = handler;
}

async function apiFetch(input: string, init?: RequestInit): Promise<Response> {
  const response = await fetch(input, { ...init, cache: "no-store" });
  // A wrong journal password is also a 401, so the message is checked too
  if (response.status === 401 && (await readError(response.clone())) === SESSION_ENDED) {
    onSessionEnded();
  }
  return response;
}

async function postAuth(action: string, body: Record<string, string>): Promise<{ signed_in?: boolean; detail?: string }> {
  const response = await apiFetch(`/api/auth/${action}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function getSession(): Promise<Session> {
  const response = await apiFetch("/api/auth/session");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export function signUp(email: string, password: string) {
  return postAuth("signup", { email, password });
}

export function logIn(email: string, password: string) {
  return postAuth("login", { email, password });
}

export function confirmEmail(token: string, password: string) {
  return postAuth("confirm", { token, password });
}

export function askForReset(email: string) {
  return postAuth("forgot-password", { email });
}

export function resetPassword(token: string, password: string) {
  return postAuth("reset-password", { token, password });
}

export async function logOut(): Promise<void> {
  const response = await apiFetch("/api/auth/logout", { method: "POST" });
  if (!response.ok && response.status !== 401) {
    throw new Error(await readError(response));
  }
}

async function readError(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    // Fall through to a generic message.
  }
  return "Something went wrong. Please try again.";
}

export async function getProfile(): Promise<Profile | null> {
  const response = await apiFetch("/api/profile");
  if (response.status === 404) {
    return null;
  }
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function saveProfile(profile: Profile): Promise<Profile> {
  const response = await apiFetch("/api/profile", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function listFiles(): Promise<TerminationFile[]> {
  const response = await apiFetch("/api/files");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.files ?? [];
}

export async function uploadFile(file: File): Promise<TerminationFile> {
  const form = new FormData();
  form.append("file", file);
  const response = await apiFetch("/api/files", { method: "POST", body: form });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function deleteFile(id: string): Promise<void> {
  const response = await apiFetch(`/api/files/${id}`, { method: "DELETE" });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function getChecklist(): Promise<ChecklistTask[]> {
  const response = await apiFetch("/api/checklist");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.tasks ?? [];
}

export async function addTask(title: string): Promise<ChecklistTask> {
  const response = await apiFetch("/api/checklist/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function patchTask(
  id: string,
  status: ChecklistTask["status"],
): Promise<ChecklistTask> {
  const response = await apiFetch(`/api/checklist/tasks/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function appendNote(id: string, body: string): Promise<ChecklistTask> {
  const response = await apiFetch(`/api/checklist/tasks/${id}/notes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ body }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export type Journal = {
  entry_date: string;
  body: string;
  word_count: number;
  updated_at: string;
};

export async function getJournalStatus(): Promise<{ configured: boolean }> {
  const response = await apiFetch("/api/journals/status");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function setupJournals(password: string): Promise<string> {
  const response = await apiFetch("/api/journals/setup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.token;
}

export async function unlockJournals(password: string): Promise<string> {
  const response = await apiFetch("/api/journals/unlock", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password }),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.token;
}

export async function listJournals(token: string): Promise<Journal[]> {
  const response = await apiFetch("/api/journals", {
    headers: { "X-Journal-Token": token },
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.journals ?? [];
}

export async function saveJournal(
  token: string,
  entryDate: string,
  body: string,
  localToday: string,
  keepalive = false,
): Promise<Journal | null> {
  const response = await apiFetch(`/api/journals/${entryDate}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json", "X-Journal-Token": token },
    body: JSON.stringify({ body, local_today: localToday }),
    keepalive,
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  if (response.status === 204) {
    return null;
  }
  return response.json();
}

export async function deleteJournal(token: string, entryDate: string): Promise<void> {
  const response = await apiFetch(`/api/journals/${entryDate}`, {
    method: "DELETE",
    headers: { "X-Journal-Token": token },
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function resetJournals(): Promise<void> {
  const response = await apiFetch("/api/journals/reset", { method: "POST" });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export type ReminderOffset = "at_time" | "15_minutes" | "1_hour" | "1_day";

export type CalendarReminder = {
  id: string;
  event_id: string;
  offset: ReminderOffset;
  send_at_utc: string;
  status: string;
  sent_at?: string | null;
};

export type CalendarEvent = {
  id: string;
  event_type: "reminder" | "call" | "interview" | "other";
  title: string;
  date: string;
  time: string;
  starts_at_utc: string;
  time_zone: string;
  notes?: string | null;
  contact_name?: string | null;
  contact_phone_or_link?: string | null;
  company?: string | null;
  role?: string | null;
  interviewer?: string | null;
  location_or_link?: string | null;
  reminders: CalendarReminder[];
};

export type CalendarEventInput = {
  event_type: CalendarEvent["event_type"];
  title: string;
  date: string;
  time: string;
  time_zone: string;
  notes?: string;
  contact_name?: string;
  contact_phone_or_link?: string;
  company?: string;
  role?: string;
  interviewer?: string;
  location_or_link?: string;
  reminders?: ReminderOffset[];
};

export async function listEvents(): Promise<CalendarEvent[]> {
  const response = await apiFetch("/api/events");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.events ?? [];
}

export async function createEvent(event: CalendarEventInput): Promise<CalendarEvent> {
  const response = await apiFetch("/api/events", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(event),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function updateEvent(id: string, event: CalendarEventInput): Promise<CalendarEvent> {
  const response = await apiFetch(`/api/events/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(event),
  });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export async function deleteEvent(id: string): Promise<void> {
  const response = await apiFetch(`/api/events/${id}`, { method: "DELETE" });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export async function sendTestEmail(): Promise<void> {
  const response = await apiFetch("/api/email/test", { method: "POST" });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export type FailedReminder = {
  id: string;
  event_id: string;
  title: string;
  offset: string;
  send_at_utc: string;
  status: string;
};

export async function listFailedReminders(): Promise<FailedReminder[]> {
  const response = await apiFetch("/api/reminders/failed");
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  const body = await response.json();
  return body.reminders ?? [];
}

export async function deleteTask(id: string): Promise<void> {
  const response = await apiFetch(`/api/checklist/tasks/${id}`, { method: "DELETE" });
  if (!response.ok) {
    throw new Error(await readError(response));
  }
}

export type MoneyBill = {
  id: string;
  amount: number;
  due_date: string;
  frequency: string;
  lender: string;
  priority: "must_pay" | "can_wait";
};

export type MoneySpending = {
  id: string;
  category: string;
  name: string;
  amount: number;
  frequency: string;
  paid_on: string;
  can_cut: boolean;
  counts_in_runway: boolean;
  cut_confirmed: boolean;
};

export type MoneySnapshot = {
  settings: { savings: number | null; week_count: number | null; updated_at: string | null };
  severance: { id: string; amount: number; pay_date: string }[];
  unemployment: { weekly_amount: number; start_date: string; end_date: string } | null;
  income: { id: string; amount: number; arrives_on: string }[];
  bills: MoneyBill[];
  spendings: MoneySpending[];
  documents: TerminationFile[];
  hardship_drafts: {
    id: string;
    bill_id: string;
    reason: string;
    request_kind: string;
    duration: string;
    body: string;
    updated_at: string;
  }[];
};

export type RunwayResult = {
  includes_unemployment: boolean;
  week_count: number;
  weeks_covered: number;
  runs_out_on: string | null;
  short_weeks: { starts_on: string; ends_on: string }[];
  message: string | null;
};

export type RunwayResponse = {
  with_unemployment: RunwayResult;
  without_unemployment: RunwayResult;
  disclaimer: string;
};

async function moneyJson<T>(input: string, init?: RequestInit): Promise<T> {
  const response = await apiFetch(input, init);
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json();
}

export function getMoney(): Promise<MoneySnapshot> {
  return moneyJson("/api/money");
}

export function saveMoneySettings(savings: number, weekCount: number): Promise<MoneySnapshot["settings"]> {
  return moneyJson("/api/money", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ savings, week_count: weekCount }),
  });
}

export function addSeverance(amount: number, payDate: string) {
  return moneyJson("/api/money/severance", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ amount, pay_date: payDate }),
  });
}

export function saveUnemployment(weeklyAmount: number, startDate: string, endDate: string) {
  return moneyJson("/api/money/unemployment", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ weekly_amount: weeklyAmount, start_date: startDate, end_date: endDate }),
  });
}

export function addIncome(amount: number, arrivesOn: string) {
  return moneyJson("/api/money/income", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ amount, arrives_on: arrivesOn }),
  });
}

export function addBill(bill: Omit<MoneyBill, "id">) {
  return moneyJson<MoneyBill>("/api/money/bills", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(bill),
  });
}

export function addSpending(spending: Omit<MoneySpending, "id" | "cut_confirmed">) {
  return moneyJson<MoneySpending>("/api/money/spendings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(spending),
  });
}

export function confirmSpendingCut(id: string) {
  return moneyJson<MoneySpending>(`/api/money/spendings/${id}/cut`, { method: "POST" });
}

export function getSpendingSavings() {
  return moneyJson<{
    items: { spending_id: string; name: string; monthly: number; cut_confirmed: boolean }[];
    confirmed_monthly: number;
    message: string | null;
  }>("/api/money/savings");
}

export function calculateRunway(whatIf: Record<string, unknown>[] = []) {
  return moneyJson<RunwayResponse>("/api/money/runway", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ what_if: whatIf }),
  });
}

export async function uploadMoneyDocument(file: File): Promise<TerminationFile> {
  const body = new FormData();
  body.append("file", file);
  return moneyJson("/api/money/documents", { method: "POST", body });
}

export function suggestAmounts(source: "money" | "termination", documentId: string) {
  return moneyJson<{
    suggestions: { target: string; amount: number; source_line: string; document_name: string }[];
    message: string | null;
  }>("/api/money/suggestions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source, document_id: documentId }),
  });
}

export function confirmSuggestion(payload: Record<string, unknown>) {
  return moneyJson("/api/money/suggestions/confirm", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function explainRunway() {
  return moneyJson<{ explanation: string }>("/api/money/explain", { method: "POST" });
}

export function createHardship(payload: {
  bill_id: string;
  reason: string;
  request_kind: string;
  duration: string;
}) {
  return moneyJson<MoneySnapshot["hardship_drafts"][number]>("/api/money/hardship", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function saveHardship(id: string, body: string) {
  return moneyJson<MoneySnapshot["hardship_drafts"][number]>(`/api/money/hardship/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ body }),
  });
}

export type Person = {
  id: string;
  name: string;
  email?: string | null;
  phone?: string | null;
  company?: string | null;
  how_known?: string | null;
  notes?: string | null;
  created_at?: string;
  updated_at?: string;
  last_contacted?: string | null;
  how?: string | null;
  result?: string | null;
  next_follow_up?: string | null;
};

export type PersonInput = {
  name: string;
  email?: string;
  phone?: string;
  company?: string;
  how_known?: string;
  notes?: string;
};

export type ContactEntry = {
  id: string;
  person_id: string;
  contacted_on: string;
  how: string;
  result: string;
  notes?: string | null;
  follow_up_requested: boolean;
  created_at?: string;
  updated_at?: string;
};

export type FollowUp = {
  id: string;
  person_id: string;
  contact_id: string | null;
  follow_up_on: string;
  status: string;
  event_id?: string | null;
};

export type PersonDetail = Person & {
  contacts: ContactEntry[];
  follow_up: FollowUp | null;
};

export type ContactInput = {
  contacted_on: string;
  how: string;
  result: string;
  notes?: string;
  follow_up: boolean;
  follow_up_on?: string;
  follow_up_choice?: string;
};

async function peopleJson<T>(input: string, init?: RequestInit): Promise<T> {
  const response = await apiFetch(input, init);
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

export function listPeople(query: { search?: string; tab?: string; sort?: string } = {}): Promise<Person[]> {
  const params = new URLSearchParams({
    search: query.search ?? "",
    tab: query.tab ?? "all",
    sort: query.sort ?? "follow_up",
  });
  return peopleJson<{ people: Person[] }>(`/api/people?${params.toString()}`).then((body) => body.people);
}

export function getPerson(id: string): Promise<PersonDetail> {
  return peopleJson(`/api/people/${id}`);
}

export function createPerson(person: PersonInput): Promise<Person> {
  return peopleJson("/api/people", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(person),
  });
}

export function updatePerson(id: string, person: PersonInput): Promise<Person> {
  return peopleJson(`/api/people/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(person),
  });
}

export function deletePerson(id: string): Promise<void> {
  return peopleJson(`/api/people/${id}`, { method: "DELETE" });
}

export function createContact(personId: string, contact: ContactInput): Promise<{ contact: ContactEntry; follow_up: FollowUp | null }> {
  return peopleJson(`/api/people/${personId}/contacts`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(contact),
  });
}

export function updateContact(id: string, contact: ContactInput): Promise<ContactEntry> {
  return peopleJson(`/api/contacts/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(contact),
  });
}

export function deleteContact(id: string): Promise<void> {
  return peopleJson(`/api/contacts/${id}`, { method: "DELETE" });
}

export function markFollowUpDone(id: string): Promise<void> {
  return peopleJson(`/api/follow-ups/${id}/done`, { method: "POST" });
}

export function moveFollowUp(id: string, followUpOn: string): Promise<FollowUp> {
  return peopleJson(`/api/follow-ups/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ follow_up_on: followUpOn }),
  });
}

export type FollowUpResult = {
  created: boolean;
  follow_up: FollowUp;
  message?: string;
};

export async function addPersonFollowUp(
  personId: string,
  choice: { follow_up_on?: string; follow_up_choice?: string },
): Promise<FollowUpResult> {
  const response = await apiFetch(`/api/people/${personId}/follow-ups`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(choice),
  });
  if (response.status === 409) {
    const body = await response.json();
    return { created: false, follow_up: body.follow_up, message: body.detail };
  }
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return { created: true, follow_up: await response.json() };
}

export const JOB_STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected", "No response"] as const;

export type JobStatus = (typeof JOB_STATUSES)[number];

export type JobApplication = {
  id: string;
  company: string;
  company_address?: string | null;
  position: string;
  type_of_work?: string | null;
  job_id?: string | null;
  found_at?: string | null;
  link?: string | null;
  description?: string | null;
  person_contacted?: string | null;
  notes?: string | null;
  status: JobStatus;
  applied_on?: string | null;
  resume_id?: string | null;
  resume_name?: string | null;
  created_at?: string;
  updated_at?: string;
};

export type JobApplicationInput = {
  company: string;
  company_address?: string;
  position: string;
  type_of_work?: string;
  job_id?: string;
  found_at?: string;
  link?: string;
  description?: string;
  person_contacted?: string;
  notes?: string;
  status?: JobStatus;
  applied_on?: string | null;
  resume_id?: string | null;
  prepare_run_id?: string | null;
};

export type StatusChange = {
  id: string;
  status: JobStatus;
  changed_on: string;
  is_start: boolean;
};

export type CompanyPerson = {
  id: string;
  name: string;
  email?: string | null;
  phone?: string | null;
  company?: string | null;
  next_follow_up?: string | null;
};

export type JobApplicationDetail = JobApplication & {
  history: StatusChange[];
  people: CompanyPerson[];
};

export type ResumeVersion = {
  id: string;
  original_name: string;
  content_type?: string | null;
  size_bytes: number;
  is_main: boolean;
  uploaded_at: string;
  used_by: number;
};

export type WorkActivityInput = {
  activity_on: string;
  company?: string;
  company_address?: string;
  person_contacted?: string;
  type_of_work?: string;
  result?: string;
};

export type WorkActivity = WorkActivityInput & {
  id: string;
};

export type EddField = "company" | "company_address" | "person_contacted" | "type_of_work" | "result";

export type EddRow = {
  week_start: string;
  date: string;
  company?: string | null;
  company_address?: string | null;
  person_contacted?: string | null;
  type_of_work?: string | null;
  result?: string | null;
  missing: EddField[];
  source: "application" | "activity";
  source_id: string;
};

export type EddWeek = {
  week_start: string;
  week_end: string;
  rows: EddRow[];
};

export type CertificationSetting = {
  enabled: boolean;
  first_on?: string | null;
  upcoming: string[];
  myedd_url: string;
};

async function jobsJson<T>(input: string, init?: RequestInit): Promise<T> {
  const response = await apiFetch(input, init);
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.json();
}

function jsonBody(method: string, body: unknown): RequestInit {
  return { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) };
}

export function listApplications(): Promise<JobApplication[]> {
  return jobsJson<{ applications: JobApplication[] }>("/api/jobs/applications").then((body) => body.applications);
}

export function getApplication(id: string): Promise<JobApplicationDetail> {
  return jobsJson(`/api/jobs/applications/${id}`);
}

export function createApplication(application: JobApplicationInput): Promise<JobApplication> {
  return jobsJson("/api/jobs/applications", jsonBody("POST", application));
}

export function updateApplication(id: string, application: JobApplicationInput): Promise<JobApplication> {
  return jobsJson(`/api/jobs/applications/${id}`, jsonBody("PUT", application));
}

export function changeApplicationStatus(id: string, status: JobStatus, changedOn: string): Promise<JobApplicationDetail> {
  return jobsJson(`/api/jobs/applications/${id}/status`, jsonBody("POST", { status, changed_on: changedOn }));
}

export function deleteApplication(id: string): Promise<void> {
  return jobsJson(`/api/jobs/applications/${id}`, { method: "DELETE" });
}

export function listResumes(): Promise<ResumeVersion[]> {
  return jobsJson<{ resumes: ResumeVersion[] }>("/api/jobs/resumes").then((body) => body.resumes);
}

export function uploadResume(file: File): Promise<ResumeVersion> {
  const form = new FormData();
  form.append("file", file);
  return jobsJson("/api/jobs/resumes", { method: "POST", body: form });
}

export function makeMainResume(id: string): Promise<void> {
  return jobsJson(`/api/jobs/resumes/${id}/main`, { method: "POST" });
}

export type ResumeDeletePreview = {
  resume_id: string;
  original_name: string;
  pasted_text: { application_id: string; company: string; position: string; run_id: string; kind: string }[];
  drafts: { application_id: string; company: string; position: string; item_id: string; kind: string }[];
  applied_copies: { application_id: string; company: string; position: string }[];
};

export function resumeDeletePreview(id: string): Promise<ResumeDeletePreview> {
  return jobsJson(`/api/jobs/resumes/${id}/delete-preview`);
}

export function deleteResume(id: string, copies: "delete" | "keep" = "delete"): Promise<void> {
  return jobsJson(`/api/jobs/resumes/${id}?copies=${copies}`, { method: "DELETE" });
}

export function resumeDownloadUrl(id: string): string {
  return `/api/jobs/resumes/${id}`;
}

export function getEddRecord(): Promise<EddWeek[]> {
  return jobsJson<{ weeks: EddWeek[] }>("/api/jobs/edd").then((body) => body.weeks);
}

export function createActivity(activity: WorkActivityInput): Promise<WorkActivity> {
  return jobsJson("/api/jobs/activities", jsonBody("POST", activity));
}

export function updateActivity(id: string, activity: WorkActivityInput): Promise<WorkActivity> {
  return jobsJson(`/api/jobs/activities/${id}`, jsonBody("PUT", activity));
}

export function deleteActivity(id: string): Promise<void> {
  return jobsJson(`/api/jobs/activities/${id}`, { method: "DELETE" });
}

export function eddExportUrl(format: "csv" | "pdf", weeks: string[]): string {
  const params = new URLSearchParams();
  weeks.forEach((week) => params.append("weeks", week));
  return `/api/jobs/edd/export.${format}?${params.toString()}`;
}

export async function downloadEddExport(format: "csv" | "pdf", weeks: string[]): Promise<Blob> {
  const response = await apiFetch(eddExportUrl(format, weeks));
  if (!response.ok) {
    throw new Error(await readError(response));
  }
  return response.blob();
}

export function getCertification(): Promise<CertificationSetting> {
  return jobsJson("/api/jobs/certification");
}

export function saveCertification(enabled: boolean, firstOn?: string): Promise<CertificationSetting> {
  return jobsJson("/api/jobs/certification", jsonBody("PUT", { enabled, first_on: firstOn ?? null }));
}

export type AgentStatus = {
  writing: boolean;
  search: boolean;
  tracing?: boolean;
  search_provider?: string;
  search_providers?: string[];
};

export type AgentRunState = "running" | "finished" | "search_limit" | "time_limit" | "cancelled" | "failed";

export type AgentStep = {
  id: number;
  at: string;
  kind: string;
  section?: string | null;
  detail: string;
  link?: string | null;
  action?: string | null;
  input?: string | null;
  reason?: string | null;
  outcome?: string | null;
};

export type AgentRun = {
  id: string;
  application_id?: string | null;
  kind: "prepare" | "research" | "interview_prep" | "draft";
  state: AgentRunState;
  input_link?: string | null;
  resume_id?: string | null;
  resume_name?: string | null;
  incomplete: string[];
  searches_used: number;
  max_searches: number;
  max_actions?: number;
  research_mode?: "agent" | "standard" | null;
  agent_failure?: string | null;
  finish_reason?: string | null;
  actions_used?: number;
  error?: string | null;
  started_at: string;
  ended_at?: string | null;
  steps: AgentStep[];
};

export type PreparedFieldName =
  | "company"
  | "company_address"
  | "position"
  | "type_of_work"
  | "job_id"
  | "found_at"
  | "link"
  | "description";

export type PrepareResult = {
  run: AgentRun;
  fields: Partial<Record<PreparedFieldName, { value?: string | null; found: boolean }>>;
  link_unreadable: boolean;
  message?: string | null;
  differences: { field: PreparedFieldName; saved?: string | null; prepared?: string | null }[];
};

export type ResumeQuote = { requirement?: string; suggestion?: string; resume_quote?: string };

export type SourcedFact = {
  statement: string;
  source_url: string;
  source_title?: string;
  date: string;
  date_kind: "published" | "read";
  supporting_text?: string;
};

export type InterviewReport = {
  summary: string;
  role_match: "this_role" | "other_role";
  source_url: string;
  source_title?: string;
  date?: string | null;
  date_kind: "published" | "read" | "not_shown";
  supporting_text?: string;
};

export type RecruiterLead = {
  name: string;
  title: string;
  source_url: string;
  source_title?: string;
  from_search_result: boolean;
  supporting_text?: string;
  date?: string;
  date_kind?: "published" | "read";
};

export type ResearchSectionState = "searching" | "found" | "nothing_found" | "failed";

export type KnownPerson = {
  person_id: string;
  name: string;
  company?: string | null;
  how_known?: string | null;
  statement: string;
  supporting_text?: string;
};

export type AgentQuestion = {
  id: string;
  run_id: string;
  question: string;
  state: "waiting" | "answered" | "skipped";
  answer?: string | null;
  asked_at: string;
  answered_at?: string | null;
};

export type PracticeQuestion = {
  question: string;
  based_on: "job" | "resume" | "interview_report";
  hint?: string | null;
  resume_quote?: string | null;
};

export type DraftReviewChange = {
  before: string;
  after: string;
  reason: string;
};

export type DraftReviewReject = {
  find?: string;
  replace?: string;
  reason?: string;
  fact?: string;
  note?: string;
};

export type DraftReview = {
  status?: "finished" | "nothing_to_change" | "not_reviewed" | "revision_failed";
  message?: string;
  first_draft?: string;
  rejected_edits?: DraftReviewReject[];
  changes?: DraftReviewChange[];
  copied_stretches?: string[];
  new_fact_warnings?: string[];
};

export type AgentItemPayload = {
  matches?: ResumeQuote[];
  gaps?: ResumeQuote[];
  wording?: ResumeQuote[];
  topic?: string;
  facts?: SourcedFact[];
  reports?: InterviewReport[];
  leads?: RecruiterLead[];
  questions?: PracticeQuestion[];
  people?: KnownPerson[];
  not_found?: boolean;
  state?: ResearchSectionState;
  error?: string;
  made_by?: "agent" | "standard";
  incomplete_reason?: string;
  review?: DraftReview;
  reused_from_application_id?: string;
  reused_from_company?: string;
  reused_from_position?: string;
  reused_finished_on?: string;
};

export type AgentItem = {
  id: string;
  application_id: string;
  run_id: string;
  kind:
    | "referral_request"
    | "comparison"
    | "cover_letter"
    | "research"
    | "interview_reports"
    | "recruiter"
    | "people_known"
    | "practice_questions"
    | "fit_skills"
    | "fit_experience"
    | "fit_goals";
  state: "waiting" | "approved" | "check_failed" | "discarded";
  payload: AgentItemPayload;
  text?: string | null;
  edited: boolean;
  person_id?: string | null;
  person_name?: string | null;
  resume_id?: string | null;
  resume_name?: string | null;
  check_message?: string | null;
  created_at: string;
  decided_at?: string | null;
};

export type AgentSuggestion = {
  id: string;
  application_id: string;
  status_change_id?: string | null;
  kind: "follow_up" | "interview_event";
  proposed_on?: string | null;
  note?: string | null;
  state: "waiting" | "approved" | "dismissed";
  event_id?: string | null;
  created_at: string;
};

export type AgentSummary = {
  running: AgentRun | null;
  runs: AgentRun[];
  items: AgentItem[];
  suggestions: AgentSuggestion[];
  questions?: AgentQuestion[];
  waiting_count: number;
  fit?: {
    available: boolean;
    label?: string;
    partial?: boolean;
    total?: number | null;
    total_state?: "waiting" | "final" | "not_available";
    profile_note?: string | null;
    parts?: Array<{
      id?: string;
      kind: string;
      state: string;
      score?: number | null;
      reason?: string | null;
      evidence?: string | null;
      unscored_reason?: string | null;
    }>;
  };
  fit_checks?: {
    location: { result: string; quote: string };
    remote: { result: string; quote: string };
    authorization: { result: string; quote: string };
  } | null;
  applied_copy?: {
    available: boolean;
    applied_on?: string;
    posting_text?: string;
    resume_text?: string;
    letter_text?: string;
  };
  followups?: AgentSuggestion[];
  instruction_lines?: string[];
};

export type SuggestionAction = {
  action: "approve" | "dismiss";
  date?: string;
  time?: string;
  interviewer?: string;
  location_or_link?: string;
};

export class AgentRequestError extends Error {
  status: number;
  needs: string | null;
  instructionLines: string[];

  constructor(message: string, status: number, needs: string | null, instructionLines: string[] = []) {
    super(message);
    this.status = status;
    this.needs = needs;
    this.instructionLines = instructionLines;
  }
}

async function agentJson<T>(input: string, init?: RequestInit): Promise<T> {
  const response = await apiFetch(input, init);
  if (!response.ok) {
    let detail = "Something went wrong. Please try again.";
    let needs: string | null = null;
    let instructionLines: string[] = [];
    try {
      const body = await response.json();
      if (typeof body.detail === "string") {
        detail = body.detail;
      }
      if (typeof body.needs === "string") {
        needs = body.needs;
      }
      if (Array.isArray(body.instruction_lines)) {
        instructionLines = body.instruction_lines.filter((line: unknown) => typeof line === "string");
      }
    } catch {
      // Keep the generic message.
    }
    throw new AgentRequestError(detail, response.status, needs, instructionLines);
  }
  return response.json();
}

export function getAgentStatus(): Promise<AgentStatus> {
  return agentJson("/api/jobs/agent/status");
}

export function saveSearchProvider(provider: string): Promise<{
  search_provider: string;
  search: boolean;
  search_providers: string[];
}> {
  return agentJson("/api/jobs/agent/search-provider", jsonBody("PUT", { provider }));
}

export function prepareApplication(
  input: { link?: string; text?: string; application_id?: string; safety_confirmed?: boolean },
  signal?: AbortSignal,
): Promise<PrepareResult> {
  return agentJson("/api/jobs/agent/prepare", { ...jsonBody("POST", input), signal });
}

export function getAgentSummary(applicationId: string): Promise<AgentSummary> {
  return agentJson(`/api/jobs/applications/${applicationId}/agent`);
}

export function startResearch(
  applicationId: string,
  input: { resume_id?: string | null; resume_text?: string | null; safety_confirmed?: boolean },
): Promise<AgentRun> {
  return agentJson(`/api/jobs/applications/${applicationId}/agent/research`, jsonBody("POST", input));
}

export function retryResearchSection(applicationId: string, section: string): Promise<AgentRun> {
  return agentJson(`/api/jobs/applications/${applicationId}/agent/research/${section}/retry`, { method: "POST" });
}

export function startDraft(applicationId: string): Promise<AgentRun> {
  return agentJson(`/api/jobs/applications/${applicationId}/agent/draft`, { method: "POST" });
}

export function startInterviewPrep(
  applicationId: string,
  input: { safety_confirmed?: boolean; use_current_files?: boolean } = {},
): Promise<AgentRun> {
  return agentJson(`/api/jobs/applications/${applicationId}/agent/interview-prep`, jsonBody("POST", input));
}

export function getAgentRun(runId: string): Promise<AgentRun> {
  return agentJson(`/api/jobs/agent/runs/${runId}`);
}

export function cancelAgentRun(runId: string): Promise<AgentRun> {
  return agentJson(`/api/jobs/agent/runs/${runId}/cancel`, { method: "POST" });
}

export function actOnAgentItem(itemId: string, action: "approve" | "discard" | "edit", text?: string): Promise<AgentItem> {
  return agentJson(`/api/jobs/agent/items/${itemId}`, jsonBody("PATCH", { action, text: text ?? null }));
}

export function actOnAgentQuestion(id: string, action: "answer" | "skip", answer?: string): Promise<AgentQuestion> {
  return agentJson(`/api/jobs/agent/questions/${id}`, jsonBody("PATCH", { action, answer: answer ?? null }));
}

export function coverLetterUrl(itemId: string, format: "pdf" | "docx"): string {
  return `/api/jobs/agent/items/${itemId}/cover-letter.${format}`;
}

export function actOnAgentSuggestion(
  suggestionId: string,
  action: SuggestionAction,
): Promise<{ suggestion: AgentSuggestion; event: CalendarEvent | null }> {
  return agentJson(`/api/jobs/agent/suggestions/${suggestionId}`, jsonBody("PATCH", action));
}
