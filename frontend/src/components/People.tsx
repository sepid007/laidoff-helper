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
import Panel from "./shared/Panel";
import StatusMessage from "./shared/StatusMessage";

type Props = {
  active?: boolean;
};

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

export default function People({ active = true }: Props) {
  const [people, setPeople] = useState<Person[]>([]);
  const [search, setSearch] = useState("");
  const [tab, setTab] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [form, setForm] = useState<PersonInput>(blankPerson());
  const [editingId, setEditingId] = useState<string | null>(null);
  const [selected, setSelected] = useState<PersonDetail | null>(null);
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

  async function loadList(nextSearch = search, nextTab = tab) {
    const request = ++listRequest.current;
    const rows = await listPeople({ search: nextSearch, tab: nextTab, sort: "follow_up" });
    if (request !== listRequest.current) {
      return rows;
    }
    setPeople(rows);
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

  async function openPerson(id: string) {
    setError("");
    try {
      const detail = await getPerson(id);
      setSelected(detail);
      setMoveDate(detail.follow_up?.follow_up_on ?? "");
      resetContactForm();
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
      setForm(blankPerson());
      setEditingId(null);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save person");
    }
  }

  function startEdit(person: Person) {
    setEditingId(person.id);
    setForm({
      name: person.name,
      email: person.email ?? "",
      phone: person.phone ?? "",
      company: person.company ?? "",
      how_known: person.how_known ?? "",
      notes: person.notes ?? "",
    });
  }

  async function handleDeletePerson(person: Person) {
    const confirmed = window.confirm(
      `Delete ${person.name}? Their history and follow-ups will also be deleted.`,
    );
    if (!confirmed) {
      return;
    }
    setError("");
    try {
      await deletePerson(person.id);
      const nextSelected = selected?.id === person.id ? undefined : selected?.id;
      if (selected?.id === person.id) {
        setSelected(null);
      }
      if (editingId === person.id) {
        setEditingId(null);
        setForm(blankPerson());
      }
      setNotice("Person deleted.");
      await load(nextSelected ?? null);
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

  if (!active) {
    return (
      <Panel id="people-panel" title="People" className="people-section">
        <p className="hint">People stays ready when you come back.</p>
      </Panel>
    );
  }

  return (
    <Panel id="people-panel" title="People" className="people-section">
      {loading ? <StatusMessage kind="loading" message="Loading People..." /> : null}
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      <div className="people-toolbar">
        <Field id="people-search" label="Search by name or company">
          <input
            id="people-search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </Field>
        <Button type="button" variant="secondary" onClick={() => void refreshList()}>
          Sort by follow-up date
        </Button>
      </div>

      <div className="people-tabs" role="tablist" aria-label="People tabs">
        {TABS.map(([value, label]) => (
          <Button
            key={value}
            type="button"
            variant={tab === value ? "primary" : "secondary"}
            onClick={() => setTab(value)}
          >
            {label}
          </Button>
        ))}
      </div>

      {!loading && noneSaved ? (
        <StatusMessage kind="empty" message="There are no people yet." />
      ) : null}
      {!loading && filteredEmpty ? (
        <StatusMessage kind="empty" message="No people match." />
      ) : null}

      {!loading && people.length > 0 ? (
        <div className="people-table-wrap">
          <table className="people-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Company</th>
                <th>Last contacted</th>
                <th>How</th>
                <th>Result</th>
                <th>Next follow-up</th>
                <th>Contact</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {people.map((person) => (
                <tr key={person.id} className="people-row">
                  <td data-label="Name">{person.name}</td>
                  <td data-label="Company">{person.company || ""}</td>
                  <td data-label="Last contacted">{person.last_contacted || ""}</td>
                  <td data-label="How">{person.how || ""}</td>
                  <td data-label="Result">{person.result || ""}</td>
                  <td data-label="Next follow-up">{person.next_follow_up || ""}</td>
                  <td data-label="Contact">
                    {person.email ? <a href={`mailto:${person.email}`}>{person.email}</a> : null}
                    {person.email && person.phone ? " · " : null}
                    {person.phone ? <a href={`tel:${person.phone}`}>{person.phone}</a> : null}
                  </td>
                  <td className="people-row-actions" data-label="Actions">
                    <Button type="button" variant="secondary" onClick={() => void openPerson(person.id)}>
                      Open {person.name}
                    </Button>
                    <Button type="button" variant="secondary" onClick={() => startEdit(person)}>
                      Edit {person.name}
                    </Button>
                    <Button type="button" variant="danger" onClick={() => void handleDeletePerson(person)}>
                      Delete {person.name}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      <form className="people-form" onSubmit={(event) => void handleSavePerson(event)}>
        <h3>{editingId ? "Edit person" : "Add person"}</h3>
        <Field id="person-name" label="Name">
          <input id="person-name" value={form.name} onChange={(event) => updateForm("name", event.target.value)} />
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
          {editingId ? (
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                setEditingId(null);
                setForm(blankPerson());
              }}
            >
              Cancel edit
            </Button>
          ) : null}
        </div>
      </form>

      {selected ? (
        <div className="people-detail">
          <h3>{selected.name}</h3>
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
          {selected.how_known ? <p>How I know them: {selected.how_known}</p> : null}
          {selected.notes ? <p>Notes: {selected.notes}</p> : null}

          {selected.follow_up ? (
            <div className="people-follow-up">
              <p>Next follow-up: {selected.follow_up.follow_up_on}</p>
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
                    {contact.contacted_on} · {contact.how} · {contact.result}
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
    </Panel>
  );
}
