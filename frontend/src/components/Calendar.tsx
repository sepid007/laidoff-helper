import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import FullCalendar, { type CalendarRef } from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/react/daygrid";
import listPlugin from "@fullcalendar/react/list";
import timeGridPlugin from "@fullcalendar/react/timegrid";
import classicTheme from "@fullcalendar/react/themes/classic";
import "@fullcalendar/react/skeleton.css";
import "@fullcalendar/react/themes/classic/theme.css";
import "@fullcalendar/react/themes/classic/palette.css";
import "temporal-polyfill/global";
import {
  CalendarEvent,
  CalendarEventInput,
  FailedReminder,
  ReminderOffset,
  createEvent,
  deleteEvent,
  getProfile,
  listEvents,
  listFailedReminders,
  sendTestEmail,
  updateEvent,
} from "../api";
import {
  dateKey,
  federalHolidaysAround,
  holidayEventId,
  holidayTitle,
  isHolidayEventId,
} from "../holidays";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";
import Tabs from "./shared/Tabs";

type Props = {
  active?: boolean;
};

type ViewName = "month" | "week" | "list";

const VIEW_MAP: Record<ViewName, string> = {
  month: "dayGridMonth",
  week: "timeGridWeek",
  list: "listMonth",
};

const VIEW_TABS = [
  ["month", "Month"],
  ["week", "Week"],
  ["list", "List"],
] as const;

const REMINDER_CHOICES: { offset: ReminderOffset; label: string }[] = [
  { offset: "at_time", label: "At the event time" },
  { offset: "15_minutes", label: "15 minutes before" },
  { offset: "1_hour", label: "1 hour before" },
  { offset: "1_day", label: "1 day before" },
];

function blankForm(): CalendarEventInput {
  return {
    event_type: "reminder",
    title: "",
    date: "",
    time: "",
    time_zone: Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC",
    notes: "",
    contact_name: "",
    contact_phone_or_link: "",
    company: "",
    role: "",
    interviewer: "",
    location_or_link: "",
    reminders: ["1_hour"],
  };
}

function formFromEvent(event: CalendarEvent): CalendarEventInput {
  return {
    event_type: event.event_type,
    title: event.title,
    date: event.date,
    time: event.time,
    time_zone: event.time_zone,
    notes: event.notes ?? "",
    contact_name: event.contact_name ?? "",
    contact_phone_or_link: event.contact_phone_or_link ?? "",
    company: event.company ?? "",
    role: event.role ?? "",
    interviewer: event.interviewer ?? "",
    location_or_link: event.location_or_link ?? "",
    reminders: event.reminders.map((reminder) => reminder.offset),
  };
}

export default function Calendar({ active = true }: Props) {
  const calendarRef = useRef<CalendarRef | null>(null);
  const titleField = useRef<HTMLInputElement>(null);
  const [events, setEvents] = useState<CalendarEvent[]>([]);
  const [failed, setFailed] = useState<FailedReminder[]>([]);
  const [profileEmail, setProfileEmail] = useState("");
  const [view, setView] = useState<ViewName>("month");
  const [visibleYear, setVisibleYear] = useState(() => new Date().getFullYear());
  const [form, setForm] = useState<CalendarEventInput>(blankForm);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [formOpen, setFormOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const [loaded, failedReminders, profile] = await Promise.all([
        listEvents(),
        listFailedReminders(),
        getProfile(),
      ]);
      setEvents(loaded);
      setFailed(failedReminders);
      setProfileEmail(profile?.email ?? "");
      const eventId = new URLSearchParams(window.location.hash.split("?")[1] ?? "").get("event");
      const match = loaded.find((event) => event.id === eventId);
      if (match) {
        openEdit(match);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load calendar");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (active) {
      void load();
    }
  }, [active]);

  useEffect(() => {
    calendarRef.current?.getApi().changeView(VIEW_MAP[view]);
  }, [view]);

  useEffect(() => {
    if (!formOpen) {
      return;
    }
    titleField.current?.focus();
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setFormOpen(false);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [formOpen]);

  const holidays = useMemo(() => federalHolidaysAround(visibleYear), [visibleYear]);
  const holidayDates = useMemo(() => new Set(holidays.map((holiday) => holiday.date)), [holidays]);

  const calendarEvents = useMemo(
    () => [
      ...holidays.map((holiday) => ({
        id: holidayEventId(holiday),
        title: holidayTitle(holiday),
        start: holiday.date,
        allDay: true,
        editable: false,
        classNames: ["calendar-holiday"],
      })),
      ...events.map((event) => ({
        id: event.id,
        title: event.title,
        start: `${event.date}T${event.time}:00`,
      })),
    ],
    [events, holidays],
  );

  function openCreate() {
    setEditingId(null);
    setForm(blankForm());
    setFormOpen(true);
    setNotice("");
    setError("");
  }

  async function handleTestEmail() {
    setError("");
    setNotice("");
    try {
      await sendTestEmail();
      setNotice("Test email sent.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not send test email");
    }
  }

  function openEdit(event: CalendarEvent) {
    setEditingId(event.id);
    setForm(formFromEvent(event));
    setFormOpen(true);
    setNotice("");
    setError("");
  }

  function updateField<K extends keyof CalendarEventInput>(key: K, value: CalendarEventInput[K]) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(submitEvent: FormEvent) {
    submitEvent.preventDefault();
    setError("");
    setNotice("");
    setSaving(true);
    try {
      if (editingId) {
        await updateEvent(editingId, form);
        setNotice("Event updated.");
      } else {
        await createEvent(form);
        setNotice("Event saved.");
      }
      setFormOpen(false);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save event");
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!editingId) {
      return;
    }
    if (!window.confirm("Delete this event?")) {
      return;
    }
    setError("");
    try {
      await deleteEvent(editingId);
      setFormOpen(false);
      setEditingId(null);
      setNotice("Event deleted.");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete event");
    }
  }

  function toggleReminder(offset: ReminderOffset) {
    const current = form.reminders ?? [];
    const next = current.includes(offset)
      ? current.filter((item) => item !== offset)
      : [...current, offset];
    updateField("reminders", next);
  }

  return (
    <div id="calendar" className="calendar-section">
      <PageHeader
        title="Calendar"
        description="Reminders, calls, and interviews."
        actions={
          <>
            <Button variant="secondary" onClick={() => void handleTestEmail()}>
              Send test email
            </Button>
            <Button onClick={openCreate}>New event</Button>
          </>
        }
      />
      <Tabs tabs={VIEW_TABS} value={view} onChange={setView} label="Calendar views" />

      {!profileEmail ? (
        <StatusMessage
          kind="notice"
          message="Save an email address in Profile first."
        />
      ) : null}

      {failed.length > 0 ? (
        <div className="calendar-failed">
          <h3>Failed reminders</h3>
          <ul>
            {failed.map((reminder) => (
              <li key={reminder.id}>
                {reminder.title} could not be sent. The app will retry.
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      <div className="calendar-view" data-view={view}>
        <FullCalendar
          ref={calendarRef}
          plugins={[classicTheme, dayGridPlugin, timeGridPlugin, listPlugin]}
          initialView={VIEW_MAP[view]}
          headerToolbar={{ left: "prev,next today", center: "title", right: "" }}
          height="auto"
          events={calendarEvents}
          datesSet={(info) => {
            setVisibleYear(info.view.currentStart.getUTCFullYear());
          }}
          dayCellClass={(info) => (holidayDates.has(dateKey(info.date)) ? "calendar-holiday-day" : "")}
          dayHeaderClass={(info) =>
            view !== "list" && (info.dow === 0 || info.dow === 6) ? "calendar-weekend-header" : ""
          }
          eventClass={(info) => (isHolidayEventId(info.event.id) ? "calendar-holiday" : "")}
          eventClick={(info) => {
            if (isHolidayEventId(info.event.id)) {
              return;
            }
            const match = events.find((event) => event.id === info.event.id);
            if (match) {
              openEdit(match);
            }
          }}
        />
      </div>

      {loading ? <StatusMessage kind="loading" message="Loading calendar..." /> : null}
      {!loading && events.length === 0 ? (
        <StatusMessage kind="empty" message="No events yet." />
      ) : null}

      {events.length > 0 ? (
        <Table className="calendar-event-table" wrapClassName="calendar-event-list">
          <thead>
            <tr>
              <th scope="col">Event</th>
              <th scope="col">When</th>
              <th scope="col">
                <span className="visually-hidden">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {events.map((event) => (
              <tr key={event.id}>
                <td data-label="Event">{event.title}</td>
                <td data-label="When">
                  {event.date} {event.time} {event.time_zone}
                </td>
                <td className="calendar-row-actions" data-label="Actions">
                  <Button variant="secondary" onClick={() => openEdit(event)}>
                    {`Edit ${event.title}`}
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      ) : null}

      {formOpen ? (
        <>
          <button
            type="button"
            className="calendar-panel-backdrop"
            aria-label="Close panel"
            onClick={() => setFormOpen(false)}
          />
          <aside
            className="calendar-side-panel"
            role="dialog"
            aria-modal="true"
            aria-labelledby="calendar-panel-title"
          >
            <div className="calendar-side-panel-header">
              <h3 id="calendar-panel-title">{editingId ? "Edit event" : "New event"}</h3>
              <button
                type="button"
                className="calendar-panel-close"
                aria-label="Close"
                onClick={() => setFormOpen(false)}
              >
                ×
              </button>
            </div>
            {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
        <form id="event-form" className="calendar-form" onSubmit={handleSubmit}>
          <Field id="event-type" label="Type">
            <select
              id="event-type"
              value={form.event_type}
              onChange={(change) =>
                updateField("event_type", change.target.value as CalendarEventInput["event_type"])
              }
            >
              <option value="reminder">Reminder</option>
              <option value="call">Call</option>
              <option value="interview">Interview</option>
              <option value="other">Other</option>
            </select>
          </Field>
          <Field id="event-title" label="Title">
            <input
              id="event-title"
              ref={titleField}
              value={form.title}
              onChange={(change) => updateField("title", change.target.value)}
            />
          </Field>
          <Field id="event-date" label="Date">
            <input
              id="event-date"
              type="date"
              value={form.date}
              onChange={(change) => updateField("date", change.target.value)}
            />
          </Field>
          <Field id="event-time" label="Time">
            <input
              id="event-time"
              type="time"
              value={form.time}
              onChange={(change) => updateField("time", change.target.value)}
            />
          </Field>
          <Field id="event-time-zone" label="Time zone">
            <input
              id="event-time-zone"
              value={form.time_zone}
              onChange={(change) => updateField("time_zone", change.target.value)}
            />
          </Field>
          <Field id="event-notes" label="Notes">
            <textarea
              id="event-notes"
              rows={3}
              value={form.notes ?? ""}
              onChange={(change) => updateField("notes", change.target.value)}
            />
          </Field>
          {form.event_type === "call" ? (
            <>
              <Field id="event-contact-name" label="Contact name">
                <input
                  id="event-contact-name"
                  value={form.contact_name ?? ""}
                  onChange={(change) => updateField("contact_name", change.target.value)}
                />
              </Field>
              <Field id="event-contact" label="Phone number or link">
                <input
                  id="event-contact"
                  value={form.contact_phone_or_link ?? ""}
                  onChange={(change) => updateField("contact_phone_or_link", change.target.value)}
                />
              </Field>
            </>
          ) : null}
          {form.event_type === "interview" ? (
            <>
              <Field id="event-company" label="Company">
                <input
                  id="event-company"
                  value={form.company ?? ""}
                  onChange={(change) => updateField("company", change.target.value)}
                />
              </Field>
              <Field id="event-role" label="Role">
                <input
                  id="event-role"
                  value={form.role ?? ""}
                  onChange={(change) => updateField("role", change.target.value)}
                />
              </Field>
              <Field id="event-interviewer" label="Interviewer">
                <input
                  id="event-interviewer"
                  value={form.interviewer ?? ""}
                  onChange={(change) => updateField("interviewer", change.target.value)}
                />
              </Field>
              <Field id="event-location" label="Location or link">
                <input
                  id="event-location"
                  value={form.location_or_link ?? ""}
                  onChange={(change) => updateField("location_or_link", change.target.value)}
                />
              </Field>
            </>
          ) : null}
          <fieldset className="calendar-reminders">
            <legend>Email reminders</legend>
            {REMINDER_CHOICES.map((choice) => (
              <label key={choice.offset}>
                <input
                  type="checkbox"
                  checked={(form.reminders ?? []).includes(choice.offset)}
                  onChange={() => toggleReminder(choice.offset)}
                />
                {choice.label}
              </label>
            ))}
          </fieldset>
          <div className="calendar-form-actions">
            <Button type="submit" disabled={saving}>
              Save event
            </Button>
            <Button variant="secondary" onClick={() => setFormOpen(false)}>
              Cancel
            </Button>
            {editingId ? (
              <Button variant="danger" onClick={() => void handleDelete()}>
                Delete event
              </Button>
            ) : null}
          </div>
        </form>
          </aside>
        </>
      ) : null}

      {saving ? <StatusMessage kind="loading" message="Saving event..." /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {error && !formOpen ? <StatusMessage kind="error" className="error" message={error} /> : null}
    </div>
  );
}
