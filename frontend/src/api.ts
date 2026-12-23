export type Profile = {
  name: string;
  last_employer?: string | null;
  last_day_of_work?: string | null;
  contact_information?: string | null;
  notes?: string | null;
  email?: string | null;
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

function apiFetch(input: string, init?: RequestInit): Promise<Response> {
  return fetch(input, { ...init, cache: "no-store" });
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
