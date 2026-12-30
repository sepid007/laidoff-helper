import { FormEvent, useEffect, useRef, useState } from "react";
import {
  ContactEntry,
  Person,
  PersonDetail,
  PersonInput,
  createContact,
  createPerson,
  deleteContact,
  deletePerson,
  getPerson,
  listPeople,
  markFollowUpDone,
  moveFollowUp,
  updateContact,
  updatePerson,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusLabel from "./shared/StatusLabel";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";
import Tabs from "./shared/Tabs";

type Props = {
  active?: boolean;
};

type Panel = "add" | "edit" | "person" | null;

const HOW_CHOICES = ["Email", "Phone call", "Text", "LinkedIn", "In person", "Video call", "Other"];
const RESULT_CHOICES = [
  "No reply yet",
  "Replied",
  "Meeting scheduled",
  "Referred me",
  "Not able to help",
  "Other",
];
const TABS = [
  ["all", "All"],
  ["today", "Follow up today"],
  ["overdue", "Overdue"],
  ["not_contacted", "Not contacted yet"],
] as const;

const AVATAR_TONES = ["purple", "blue", "amber", "green", "gray"] as const;

function todayValue() {
  return new Date().toLocaleDateString("en-CA");
}

function blankPerson(): PersonInput {
  return { name: "", email: "", phone: "", company: "", how_known: "", notes: "" };
}

function addDays(start: string, days: number) {
  const date = new Date(`${start}T00:00:00`);
  date.setDate(date.getDate() + days);
  return date.toLocaleDateString("en-CA");
}

function fullDate(value: string) {
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-US", {
    month: "long",
    day: "numeric",
    year: "numeric",
  });
}

function shortDate(value: string) {
  const today = todayValue();
  if (value === today) {
    return "Today";
  }
  if (value === addDays(today, 1)) {
    return "Tomorrow";
  }
  return new Date(`${value}T00:00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

function DateText({ value, overdue = false }: { value: string | null | undefined; overdue?: boolean }) {
  if (!value) {
    return <span className="table-empty">—</span>;
  }
  return (
    <time className={overdue ? "people-date is-overdue" : "people-date"} dateTime={value} title={fullDate(value)}>
      {shortDate(value)}
    </time>
  );
}

function initials(name: string) {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) {
    return "?";
  }
  if (parts.length === 1) {
    return parts[0].slice(0, 2).toUpperCase();
  }
  return `${parts[0][0]}${parts[parts.length - 1][0]}`.toUpperCase();
}

function avatarTone(name: string) {
  let hash = 0;
  for (const letter of name) {
    hash = (hash + letter.charCodeAt(0)) % AVATAR_TONES.length;
  }
  return AVATAR_TONES[hash];
}

function emptyCell(value: string | null | undefined) {
  return value ? value : <span className="table-empty">—</span>;
}

function tabCounts(rows: Person[]) {
  const today = todayValue();
  return {
    all: rows.length,
    today: rows.filter((person) => person.next_follow_up === today).length,
    overdue: rows.filter((person) => Boolean(person.next_follow_up && person.next_follow_up < today)).length,
    not_contacted: rows.filter((person) => !person.last_contacted).length,
  };
}

function MailIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <rect x="3.5" y="6" width="17" height="12" rx="1.5" />
      <path d="m4.5 7.5 7.5 6 7.5-6" />
    </svg>
  );
}

function PhoneIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <path d="M7.2 4.8h2.4l1 3.2-1.6 1.2a10 10 0 0 0 5.8 5.8l1.2-1.6 3.2 1v2.4c0 .8-.6 1.5-1.4 1.6-6.4.8-12.4-5.2-11.6-11.6.1-.8.8-1.4 1.6-1.4z" />
    </svg>
  );
}

export default function People({ active = true }: Props) {
  const [people, setPeople] = useState<Person[]>([]);
  const [counts, setCounts] = useState({ all: 0, today: 0, overdue: 0, not_contacted: 0 });
  const [search, setSearch] = useState("");
  const [tab, setTab] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [form, setForm] = useState<PersonInput>(blankPerson());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [selected, setSelected] = useState<PersonDetail | null>(null);
  const [panel, setPanel] = useState<Panel>(null);
  const [menuId, setMenuId] = useState<string | null>(null);
  const [contactDate, setContactDate] = useState(todayValue());
  const [how, setHow] = useState("");
  const [result, setResult] = useState("");
  const [contactNotes, setContactNotes] = useState("");
  const [followUp, setFollowUp] = useState("no");
  const [followUpOn, setFollowUpOn] = useState("");
  const [followUpChoice, setFollowUpChoice] = useState("");
  const [editingContactId, setEditingContactId] = useState<string | null>(null);
  const [moveDate, setMoveDate] = useState("");
  const [loaded, setLoaded] = useState(false);
  const listRequest = useRef(0);
  const nameField = useRef<HTMLInputElement>(null);

  async function loadList(nextSearch = search, nextTab = tab) {
    const request = ++listRequest.current;
    const rows = await listPeople({ search: nextSearch, tab: nextTab, sort: "follow_up" });
    const everyone =
      nextTab === "all" ? rows : await listPeople({ search: nextSearch, tab: "all", sort: "follow_up" });
    if (request !== listRequest.current) {
      return rows;
    }
    setPeople(rows);
    setCounts(tabCounts(everyone));
    return rows;
  }

  async function loadSelected(selectedId: string | null) {
    if (!selectedId) {
      return;
    }
    try {
      const detail = await getPerson(selectedId);
      setSelected(detail);
      setMoveDate(detail.follow_up?.follow_up_on ?? "");
    } catch {
      setSelected(null);
    }
  }

  async function load(selectedId: string | null = selected?.id ?? null) {
    if (!loaded) {
      setLoading(true);
    }
    setError("");
    try {
      await loadList();
      await loadSelected(selectedId);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load people");
    } finally {
      setLoading(false);
      setLoaded(true);
    }
  }

  async function refreshList() {
    try {
      await loadList();
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load people");
    }
  }

  useEffect(() => {
    if (!active) {
      return;
    }
    if (!loaded) {
      void load();
      return;
    }
    void refreshList();
  }, [active, search, tab]);

  useEffect(() => {
    if (!menuId && !panel) {
      return;
    }
    function onKey(event: KeyboardEvent) {
      if (event.key !== "Escape") {
        return;
      }
      setMenuId(null);
      if (panel) {
        closePanel();
      }
    }
    function onPointer(event: MouseEvent) {
      const target = event.target as HTMLElement | null;
      if (!target?.closest(".row-menu")) {
        setMenuId(null);
      }
    }
    window.addEventListener("keydown", onKey);
    window.addEventListener("mousedown", onPointer);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("mousedown", onPointer);
    };
  }, [menuId, panel]);

  useEffect(() => {
    if (panel === "add" || panel === "edit") {
      nameField.current?.focus();
    }
  }, [panel]);

  function updateForm(key: keyof PersonInput, value: string) {
    setForm((current) => ({ ...current, [key]: value }));
  }

  function resetContactForm() {
    setContactDate(todayValue());
    setHow("");
    setResult("");
    setContactNotes("");
    setFollowUp("no");
    setFollowUpOn("");
    setFollowUpChoice("");
    setEditingContactId(null);
  }

  function closePanel() {
    setPanel(null);
    setEditingId(null);
    setForm(blankPerson());
    setSelected(null);
    resetContactForm();
  }

  function openAdd() {
    setError("");
    setEditingId(null);
    setForm(blankPerson());
    setSelected(null);
    setPanel("add");
  }

  async function openPerson(id: string) {
    setError("");
    setMenuId(null);
    try {
      const detail = await getPerson(id);
      setSelected(detail);
      setMoveDate(detail.follow_up?.follow_up_on ?? "");
      setEditingId(null);
      resetContactForm();
      setPanel("person");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load that person");
    }
  }

  async function handleSavePerson(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    try {
      if (!form.name.trim()) {
        setError("Name is required");
        return;
      }
      if (editingId) {
        await updatePerson(editingId, form);
        setNotice("Person updated.");
      } else {
        await createPerson(form);
        setNotice("Person saved.");
      }
      closePanel();
      await load(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save person");
    }
  }

  function startEdit(person: Person) {
    setMenuId(null);
    setEditingId(person.id);
    setForm({
      name: person.name,
      email: person.email ?? "",
      phone: person.phone ?? "",
      company: person.company ?? "",
      how_known: person.how_known ?? "",
      notes: person.notes ?? "",
    });
    setSelected(null);
    setPanel("edit");
  }

  async function handleDeletePerson(person: Person) {
    setMenuId(null);
    const confirmed = window.confirm(
      `Delete ${person.name}? Their history and follow-ups will also be deleted.`,
    );
    if (!confirmed) {
      return;
    }
    setError("");
    try {
      await deletePerson(person.id);
      if (selected?.id === person.id || editingId === person.id) {
        closePanel();
      }
      setNotice("Person deleted.");
      await load(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete person");
    }
  }

  async function handleSaveContact(event: FormEvent) {
    event.preventDefault();
    if (!selected) {
      return;
    }
    setError("");
    setNotice("");
    if (!how || !result) {
      setError("How and Result are required");
      return;
    }
    if (contactDate > todayValue()) {
      setError("The contact date cannot be in the future");
      return;
    }
    if (!editingContactId && followUp === "yes") {
      if (!followUpOn && !followUpChoice) {
        setError("A follow-up date is required");
        return;
      }
      if (followUpOn && followUpOn < todayValue()) {
        setError("The follow-up date must be today or later");
        return;
      }
    }
    try {
      const payload = {
        contacted_on: contactDate,
        how,
        result,
        notes: contactNotes,
        follow_up: followUp === "yes",
        follow_up_on: followUp === "yes" ? followUpOn || undefined : undefined,
        follow_up_choice: followUp === "yes" ? followUpChoice || undefined : undefined,
      };
      if (editingContactId) {
        await updateContact(editingContactId, payload);
        setNotice("Contact updated.");
      } else {
        await createContact(selected.id, payload);
        setNotice("Contact saved.");
      }
      resetContactForm();
      await openPerson(selected.id);
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save contact");
    }
  }

  function startEditContact(contact: ContactEntry) {
    setEditingContactId(contact.id);
    setContactDate(contact.contacted_on);
    setHow(contact.how);
    setResult(contact.result);
    setContactNotes(contact.notes ?? "");
    setFollowUp(contact.follow_up_requested ? "yes" : "no");
  }

  async function handleDeleteContact(contact: ContactEntry) {
    if (!selected) {
      return;
    }
    setError("");
    try {
      await deleteContact(contact.id);
      setNotice("Contact deleted.");
      await openPerson(selected.id);
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete contact");
    }
  }

  async function handleMoveFollowUp() {
    if (!selected?.follow_up) {
      return;
    }
    setError("");
    if (moveDate < todayValue()) {
      setError("The follow-up date must be today or later");
      return;
    }
    try {
      await moveFollowUp(selected.follow_up.id, moveDate);
      setNotice("Follow-up moved.");
      await openPerson(selected.id);
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not move follow-up");
    }
  }

  async function handleFollowUpDone() {
    if (!selected?.follow_up) {
      return;
    }
    setError("");
    try {
      await markFollowUpDone(selected.follow_up.id);
      setNotice("Follow-up marked done.");
      await openPerson(selected.id);
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not mark follow-up done");
    }
  }

  const filteredEmpty = people.length === 0 && (search.trim() !== "" || tab !== "all");
  const noneSaved = people.length === 0 && search.trim() === "" && tab === "all";
  const today = todayValue();
  const panelTitle = panel === "edit" ? "Edit person" : panel === "add" ? "Add person" : selected?.name ?? "";

  if (!active) {
    return (
      <div id="people-panel" className="people-section">
        <p className="hint">People stays ready when you come back.</p>
      </div>
    );
  }

  return (
    <div id="people-panel" className="people-section">
      <PageHeader
        title="People"
        description="Keep contacts and follow-ups in one place."
        actions={
          <Button type="button" onClick={openAdd}>
            Add person
          </Button>
        }
      />
      {loading ? <StatusMessage kind="loading" message="Loading People..." /> : null}
      {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      <Tabs tabs={TABS} value={tab} onChange={setTab} label="People tabs" counts={counts} />

      <div className="people-toolbar">
        <div className="people-search">
          <label className="visually-hidden" htmlFor="people-search">
            Search by name or company
          </label>
          <input
            id="people-search"
            value={search}
            placeholder="Search by name or company"
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>
        <Button type="button" variant="secondary" onClick={() => void refreshList()}>
          Sort by follow-up date
        </Button>
      </div>

      {!loading && noneSaved ? (
        <StatusMessage kind="empty" message="There are no people yet." />
      ) : null}
      {!loading && filteredEmpty ? (
        <StatusMessage kind="empty" message="No people match." />
      ) : null}

      {!loading && people.length > 0 ? (
        <Table className="people-table" wrapClassName="people-table-wrap">
          <thead>
            <tr>
              <th scope="col">Name</th>
              <th scope="col">Company</th>
              <th scope="col">Last contacted</th>
              <th scope="col">How</th>
              <th scope="col">Result</th>
              <th scope="col">Next follow-up</th>
              <th scope="col">Contact</th>
              <th scope="col">
                <span className="visually-hidden">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {people.map((person) => (
              <tr
                key={person.id}
                className="people-row"
                tabIndex={0}
                onClick={() => void openPerson(person.id)}
                onKeyDown={(event) => {
                  if (event.target !== event.currentTarget) {
                    return;
                  }
                  if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    void openPerson(person.id);
                  }
                }}
              >
                <td data-label="Name">
                  <span className="company-cell">
                    <span className={`people-avatar people-avatar-${avatarTone(person.name)}`} aria-hidden="true">
                      {initials(person.name)}
                    </span>
                    <span className="company-name">{person.name}</span>
                  </span>
                </td>
                <td data-label="Company">{emptyCell(person.company)}</td>
                <td data-label="Last contacted">
                  <DateText value={person.last_contacted} />
                </td>
                <td data-label="How">{emptyCell(person.how)}</td>
                <td data-label="Result">
                  {person.result ? <StatusLabel status={person.result} /> : <span className="table-empty">—</span>}
                </td>
                <td data-label="Next follow-up">
                  <DateText
                    value={person.next_follow_up}
                    overdue={Boolean(person.next_follow_up && person.next_follow_up < today)}
                  />
                </td>
                <td data-label="Contact">
                  {person.email || person.phone ? (
                    <span className="people-contact">
                      {person.email ? (
                        <a
                          href={`mailto:${person.email}`}
                          aria-label={`Email ${person.name}`}
                          title={person.email}
                          onClick={(event) => event.stopPropagation()}
                        >
                          <MailIcon />
                        </a>
                      ) : null}
                      {person.phone ? (
                        <a
                          href={`tel:${person.phone}`}
                          aria-label={`Call ${person.name}`}
                          title={person.phone}
                          onClick={(event) => event.stopPropagation()}
                        >
                          <PhoneIcon />
                        </a>
                      ) : null}
                    </span>
                  ) : (
                    <span className="table-empty">—</span>
                  )}
                </td>
                <td className="people-row-actions" data-label="Actions">
                  <div className={menuId === person.id ? "row-menu is-open" : "row-menu"}>
                    <button
                      type="button"
                      className="row-menu-button"
                      aria-haspopup="menu"
                      aria-expanded={menuId === person.id}
                      aria-label={`Actions for ${person.name}`}
                      onClick={(event) => {
                        event.stopPropagation();
                        setMenuId((current) => (current === person.id ? null : person.id));
                      }}
                    >
                      ⋯
                    </button>
                    {menuId === person.id ? (
                      <div className="row-menu-list" role="menu">
                        <button
                          type="button"
                          role="menuitem"
                          onClick={(event) => {
                            event.stopPropagation();
                            startEdit(person);
                          }}
                        >
                          Edit
                          <span className="visually-hidden"> {person.name}</span>
                        </button>
                        <button
                          type="button"
                          role="menuitem"
                          className="row-menu-delete"
                          onClick={(event) => {
                            event.stopPropagation();
                            void handleDeletePerson(person);
                          }}
                        >
                          Delete
                          <span className="visually-hidden"> {person.name}</span>
                        </button>
                      </div>
                    ) : null}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      ) : null}

      {panel ? (
        <>
          <button type="button" className="people-panel-backdrop" aria-label="Close panel" onClick={closePanel} />
          <aside className="people-side-panel" role="dialog" aria-modal="true" aria-labelledby="people-panel-title">
            <div className="people-side-panel-header">
              <h3 id="people-panel-title">{panelTitle}</h3>
              <button type="button" className="people-panel-close" aria-label="Close" onClick={closePanel}>
                ×
              </button>
            </div>

            {panel === "add" || panel === "edit" ? (
              <form className="people-form" onSubmit={(event) => void handleSavePerson(event)}>
                <Field id="person-name" label="Name">
                  <input
                    id="person-name"
                    ref={nameField}
                    value={form.name}
                    onChange={(event) => updateForm("name", event.target.value)}
                  />
                </Field>
                <Field id="person-email" label="Email">
                  <input
                    id="person-email"
                    type="email"
                    value={form.email ?? ""}
                    onChange={(event) => updateForm("email", event.target.value)}
                  />
                </Field>
                <Field id="person-phone" label="Phone">
                  <input
                    id="person-phone"
                    value={form.phone ?? ""}
                    onChange={(event) => updateForm("phone", event.target.value)}
                  />
                </Field>
                <Field id="person-company" label="Company">
                  <input
                    id="person-company"
                    value={form.company ?? ""}
                    onChange={(event) => updateForm("company", event.target.value)}
                  />
                </Field>
                <Field id="person-how-known" label="How I know them">
                  <input
                    id="person-how-known"
                    value={form.how_known ?? ""}
                    onChange={(event) => updateForm("how_known", event.target.value)}
                  />
                </Field>
                <Field id="person-notes" label="Notes">
                  <textarea
                    id="person-notes"
                    value={form.notes ?? ""}
                    onChange={(event) => updateForm("notes", event.target.value)}
                  />
                </Field>
                <div className="people-actions">
                  <Button type="submit">Save person</Button>
                  <Button type="button" variant="secondary" onClick={closePanel}>
                    Cancel
                  </Button>
                </div>
              </form>
            ) : null}

            {panel === "person" && selected ? (
              <div className="people-detail">
                {selected.email ? (
                  <p>
                    Email: <a href={`mailto:${selected.email}`}>{selected.email}</a>
                  </p>
                ) : null}
                {selected.phone ? (
                  <p>
                    Phone: <a href={`tel:${selected.phone}`}>{selected.phone}</a>
                  </p>
                ) : null}
                {selected.company ? <p>Company: {selected.company}</p> : null}
                {selected.how_known ? <p>How I know them: {selected.how_known}</p> : null}
                {selected.notes ? <p>Notes: {selected.notes}</p> : null}

                {selected.follow_up ? (
                  <div className="people-follow-up">
                    <p>
                      Next follow-up:{" "}
                      <DateText
                        value={selected.follow_up.follow_up_on}
                        overdue={selected.follow_up.follow_up_on < today}
                      />
                    </p>
                    <Field id="follow-up-date" label="Move follow-up date">
                      <input
                        id="follow-up-date"
                        type="date"
                        value={moveDate}
                        onChange={(event) => setMoveDate(event.target.value)}
                      />
                    </Field>
                    <div className="people-actions">
                      <Button type="button" onClick={() => void handleMoveFollowUp()}>
                        Move follow-up
                      </Button>
                      <Button type="button" variant="secondary" onClick={() => void handleFollowUpDone()}>
                        Mark follow-up done
                      </Button>
                    </div>
                  </div>
                ) : null}

                <form className="people-form" onSubmit={(event) => void handleSaveContact(event)}>
                  <h3>{editingContactId ? "Edit contact" : "Log contact"}</h3>
                  <Field id="contact-date" label="Date">
                    <input
                      id="contact-date"
                      type="date"
                      value={contactDate}
                      onChange={(event) => setContactDate(event.target.value)}
                    />
                  </Field>
                  <Field id="contact-how" label="How">
                    <select id="contact-how" value={how} onChange={(event) => setHow(event.target.value)}>
                      <option value="">Choose how</option>
                      {HOW_CHOICES.map((choice) => (
                        <option key={choice} value={choice}>
                          {choice}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field id="contact-result" label="Result">
                    <select id="contact-result" value={result} onChange={(event) => setResult(event.target.value)}>
                      <option value="">Choose result</option>
                      {RESULT_CHOICES.map((choice) => (
                        <option key={choice} value={choice}>
                          {choice}
                        </option>
                      ))}
                    </select>
                  </Field>
                  <Field id="contact-notes" label="Notes">
                    <textarea
                      id="contact-notes"
                      value={contactNotes}
                      onChange={(event) => setContactNotes(event.target.value)}
                    />
                  </Field>
                  <Field id="contact-follow-up" label="Follow up">
                    <select
                      id="contact-follow-up"
                      value={followUp}
                      onChange={(event) => setFollowUp(event.target.value)}
                    >
                      <option value="no">No</option>
                      <option value="yes">Yes</option>
                    </select>
                  </Field>
                  {followUp === "yes" && !editingContactId ? (
                    <div className="people-follow-up-choices">
                      <div className="people-actions">
                        <Button
                          type="button"
                          variant="secondary"
                          onClick={() => {
                            setFollowUpChoice("3_days");
                            setFollowUpOn(addDays(contactDate, 3));
                          }}
                        >
                          3 days
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          onClick={() => {
                            setFollowUpChoice("1_week");
                            setFollowUpOn(addDays(contactDate, 7));
                          }}
                        >
                          1 week
                        </Button>
                        <Button
                          type="button"
                          variant="secondary"
                          onClick={() => {
                            setFollowUpChoice("2_weeks");
                            setFollowUpOn(addDays(contactDate, 14));
                          }}
                        >
                          2 weeks
                        </Button>
                      </div>
                      <Field id="contact-follow-up-date" label="Follow-up date">
                        <input
                          id="contact-follow-up-date"
                          type="date"
                          value={followUpOn}
                          onChange={(event) => {
                            setFollowUpChoice("");
                            setFollowUpOn(event.target.value);
                          }}
                        />
                      </Field>
                    </div>
                  ) : null}
                  <Button type="submit">Save contact</Button>
                </form>

                <div className="people-history">
                  <h3>History</h3>
                  {selected.contacts.length === 0 ? <p>No contacts yet.</p> : null}
                  <ul>
                    {selected.contacts.map((contact) => (
                      <li key={contact.id}>
                        <p>
                          <DateText value={contact.contacted_on} /> · {contact.how} · {contact.result}
                          {contact.notes ? ` · ${contact.notes}` : ""}
                        </p>
                        <div className="people-actions">
                          <Button type="button" variant="secondary" onClick={() => startEditContact(contact)}>
                            Edit contact {contact.notes || contact.contacted_on}
                          </Button>
                          <Button type="button" variant="danger" onClick={() => void handleDeleteContact(contact)}>
                            Delete contact {contact.notes || contact.contacted_on}
                          </Button>
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            ) : null}
          </aside>
        </>
      ) : null}
    </div>
  );
}
