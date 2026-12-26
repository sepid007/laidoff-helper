import { FormEvent, useEffect, useState } from "react";
import {
  CompanyPerson,
  JOB_STATUSES,
  JobApplication,
  JobApplicationDetail,
  JobApplicationInput,
  JobStatus,
  ResumeVersion,
  addPersonFollowUp,
  changeApplicationStatus,
  createApplication,
  deleteApplication,
  getApplication,
  listApplications,
  listResumes,
  updateApplication,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import StatusMessage from "./shared/StatusMessage";

type Props = {
  openId?: string | null;
  onOpened?: () => void;
};

type FormState = {
  company: string;
  company_address: string;
  position: string;
  type_of_work: string;
  job_id: string;
  found_at: string;
  link: string;
  description: string;
  person_contacted: string;
  notes: string;
  status: JobStatus;
  applied_on: string;
  resume_id: string;
};

const FOLLOW_UP_CHOICES = [
  ["3_days", "3 days", 3],
  ["1_week", "1 week", 7],
  ["2_weeks", "2 weeks", 14],
] as const;

function todayValue() {
  return new Date().toLocaleDateString("en-CA");
}

function addDays(start: string, days: number) {
  const date = new Date(`${start}T00:00:00`);
  date.setDate(date.getDate() + days);
  return date.toLocaleDateString("en-CA");
}

function blankForm(): FormState {
  return {
    company: "",
    company_address: "",
    position: "",
    type_of_work: "",
    job_id: "",
    found_at: "",
    link: "",
    description: "",
    person_contacted: "",
    notes: "",
    status: "Saved",
    applied_on: "",
    resume_id: "",
  };
}

function formFrom(application: JobApplication): FormState {
  return {
    company: application.company,
    company_address: application.company_address ?? "",
    position: application.position,
    type_of_work: application.type_of_work ?? "",
    job_id: application.job_id ?? "",
    found_at: application.found_at ?? "",
    link: application.link ?? "",
    description: application.description ?? "",
    person_contacted: application.person_contacted ?? "",
    notes: application.notes ?? "",
    status: application.status,
    applied_on: application.applied_on ?? "",
    resume_id: application.resume_id ?? "",
  };
}

function normalized(value: string | null | undefined) {
  return (value ?? "").trim().toLocaleLowerCase();
}

function label(application: JobApplication) {
  return `${application.company} ${application.position}`;
}

export default function JobsApplications({ openId = null, onOpened }: Props) {
  const [applications, setApplications] = useState<JobApplication[]>([]);
  const [resumes, setResumes] = useState<ResumeVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [form, setForm] = useState<FormState | null>(null);
  const [editing, setEditing] = useState<JobApplication | null>(null);
  const [selected, setSelected] = useState<JobApplicationDetail | null>(null);
  const [newStatus, setNewStatus] = useState<JobStatus | "">("");
  const [statusDate, setStatusDate] = useState(todayValue());
  const [followUpFor, setFollowUpFor] = useState<string | null>(null);
  const [followUpChoice, setFollowUpChoice] = useState("");
  const [followUpOn, setFollowUpOn] = useState("");

  async function loadList() {
    const [rows, versions] = await Promise.all([listApplications(), listResumes()]);
    setApplications(rows);
    setResumes(versions);
  }

  async function load() {
    setLoading(true);
    setError("");
    try {
      await loadList();
      if (openId) {
        await openApplication(openId);
        onOpened?.();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load applications");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  function showDetail(detail: JobApplicationDetail) {
    setSelected(detail);
    const after = JOB_STATUSES.indexOf(detail.status) + 1;
    const order = [...JOB_STATUSES.slice(after), ...JOB_STATUSES.slice(0, after)];
    setNewStatus(order.find((status) => status !== "Saved" && status !== detail.status) ?? "Saved");
    setStatusDate(todayValue());
    setFollowUpFor(null);
  }

  async function openApplication(id: string) {
    setError("");
    try {
      showDetail(await getApplication(id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load that application");
    }
  }

  function startAdd() {
    setNotice("");
    setEditing(null);
    setForm(blankForm());
  }

  function startEdit(application: JobApplication) {
    setNotice("");
    setEditing(application);
    setForm(formFrom(application));
  }

  function update(key: keyof FormState, value: string) {
    setForm((current) => {
      if (!current) {
        return current;
      }
      const next = { ...current, [key]: value };
      if (key === "status" && !editing) {
        next.applied_on = value === "Saved" ? "" : current.applied_on || todayValue();
      }
      return next;
    });
  }

  async function handleSave(event: FormEvent) {
    event.preventDefault();
    if (!form) {
      return;
    }
    setError("");
    setNotice("");
    const company = form.company.trim();
    const position = form.position.trim();
    if (!company || !position) {
      setError("Company and position are required");
      return;
    }
    const duplicate = applications.find(
      (item) =>
        item.id !== editing?.id &&
        normalized(item.company) === normalized(company) &&
        normalized(item.position) === normalized(position),
    );
    if (duplicate) {
      setError(`An application for ${duplicate.position} at ${duplicate.company} already exists.`);
      return;
    }
    const showsDate = editing ? Boolean(editing.applied_on) : form.status !== "Saved";
    if (showsDate && !form.applied_on) {
      setError("Date applied is required");
      return;
    }
    if (showsDate && form.applied_on > todayValue()) {
      setError("Date applied cannot be in the future");
      return;
    }
    const payload: JobApplicationInput = {
      company,
      company_address: form.company_address,
      position,
      type_of_work: form.type_of_work,
      job_id: form.job_id,
      found_at: form.found_at,
      link: form.link,
      description: form.description,
      person_contacted: form.person_contacted,
      notes: form.notes,
      resume_id: form.resume_id || null,
    };
    try {
      if (editing) {
        if (showsDate) {
          payload.applied_on = form.applied_on;
        }
        await updateApplication(editing.id, payload);
        setNotice("Application updated.");
      } else {
        payload.status = form.status;
        payload.applied_on = showsDate ? form.applied_on : null;
        await createApplication(payload);
        setNotice("Application saved.");
      }
      const editedId = editing?.id;
      setForm(null);
      setEditing(null);
      await loadList();
      if (editedId && selected?.id === editedId) {
        await openApplication(editedId);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save application");
    }
  }

  async function handleDelete(application: JobApplication) {
    if (!window.confirm(`Delete the saved job ${application.position} at ${application.company}?`)) {
      return;
    }
    setError("");
    setNotice("");
    try {
      await deleteApplication(application.id);
      if (selected?.id === application.id) {
        setSelected(null);
      }
      setNotice("Application deleted.");
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete application");
    }
  }

  async function handleStatusChange() {
    if (!selected || !newStatus) {
      return;
    }
    setError("");
    setNotice("");
    if (!statusDate) {
      setError("Choose the status date");
      return;
    }
    if (statusDate > todayValue()) {
      setError("The status date cannot be in the future");
      return;
    }
    try {
      showDetail(await changeApplicationStatus(selected.id, newStatus, statusDate));
      setNotice("Status changed.");
      await loadList();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not change status");
    }
  }

  function startFollowUp(person: CompanyPerson) {
    setFollowUpFor(person.id);
    setFollowUpChoice("");
    setFollowUpOn("");
  }

  async function handleFollowUp(person: CompanyPerson) {
    setError("");
    setNotice("");
    if (!followUpChoice && !followUpOn) {
      setError("Choose a follow-up date");
      return;
    }
    if (!followUpChoice && followUpOn < todayValue()) {
      setError("The follow-up date must be today or later");
      return;
    }
    try {
      const result = await addPersonFollowUp(
        person.id,
        followUpChoice ? { follow_up_choice: followUpChoice } : { follow_up_on: followUpOn },
      );
      if (result.created) {
        setNotice(`Follow-up added for ${person.name} on ${result.follow_up.follow_up_on}.`);
      } else {
        setError(result.message ?? `${person.name} already has an open follow-up.`);
      }
      setFollowUpFor(null);
      if (selected) {
        const detail = await getApplication(selected.id);
        setSelected(detail);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add follow-up");
    }
  }

  const resumeChoice = (version: ResumeVersion) =>
    version.is_main ? `${version.original_name} (main)` : version.original_name;
  const showDateField = form ? (editing ? Boolean(editing.applied_on) : form.status !== "Saved") : false;

  return (
    <div className="jobs-tab">
      {loading ? <StatusMessage kind="loading" message="Loading applications..." /> : null}
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      <div className="jobs-layout">
        <div className="jobs-main">
          <div className="jobs-actions">
            <Button type="button" onClick={startAdd}>
              Add application
            </Button>
          </div>

          {!loading && !error && applications.length === 0 ? (
            <StatusMessage kind="empty" message="There are no applications yet." />
          ) : null}

          {applications.length > 0 ? (
            <div className="jobs-table-wrap">
              <table className="jobs-table">
                <thead>
                  <tr>
                    <th>Company</th>
                    <th>Position</th>
                    <th>Status</th>
                    <th>Date applied</th>
                    <th>Resume</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {applications.map((application) => (
                    <tr key={application.id}>
                      <td data-label="Company">{application.company}</td>
                      <td data-label="Position">{application.position}</td>
                      <td data-label="Status">{application.status}</td>
                      <td data-label="Date applied">{application.applied_on ?? ""}</td>
                      <td data-label="Resume">{application.resume_name ?? ""}</td>
                      <td className="jobs-row-actions" data-label="Actions">
                        <Button type="button" variant="secondary" onClick={() => void openApplication(application.id)}>
                          Open
                          <span className="visually-hidden"> {label(application)}</span>
                        </Button>
                        <Button type="button" variant="secondary" onClick={() => startEdit(application)}>
                          Edit
                          <span className="visually-hidden"> {label(application)}</span>
                        </Button>
                        {application.status === "Saved" ? (
                          <Button type="button" variant="danger" onClick={() => void handleDelete(application)}>
                            Delete
                          <span className="visually-hidden"> {label(application)}</span>
                          </Button>
                        ) : null}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : null}

          {form ? (
            <form className="jobs-form" onSubmit={(event) => void handleSave(event)}>
              <h3>{editing ? "Edit application" : "Add application"}</h3>
              <Field id="job-company" label="Company">
                <input id="job-company" value={form.company} onChange={(event) => update("company", event.target.value)} />
              </Field>
              <Field id="job-position" label="Position">
                <input
                  id="job-position"
                  value={form.position}
                  onChange={(event) => update("position", event.target.value)}
                />
              </Field>
              <Field id="job-company-address" label="Company address">
                <input
                  id="job-company-address"
                  value={form.company_address}
                  onChange={(event) => update("company_address", event.target.value)}
                />
              </Field>
              <Field id="job-type-of-work" label="Type of work">
                <input
                  id="job-type-of-work"
                  value={form.type_of_work}
                  onChange={(event) => update("type_of_work", event.target.value)}
                />
              </Field>
              <Field id="job-id" label="Job ID (optional)">
                <input id="job-id" value={form.job_id} onChange={(event) => update("job_id", event.target.value)} />
              </Field>
              <Field id="job-found-at" label="Where I found it">
                <input
                  id="job-found-at"
                  value={form.found_at}
                  onChange={(event) => update("found_at", event.target.value)}
                />
              </Field>
              <Field id="job-link" label="Link">
                <input
                  id="job-link"
                  type="url"
                  value={form.link}
                  onChange={(event) => update("link", event.target.value)}
                />
              </Field>
              <Field id="job-person-contacted" label="Person contacted">
                <input
                  id="job-person-contacted"
                  value={form.person_contacted}
                  onChange={(event) => update("person_contacted", event.target.value)}
                />
              </Field>
              {editing ? (
                <p className="hint jobs-wide">
                  Status: {editing.status}. Open the application to change its status.
                </p>
              ) : (
                <Field id="job-status" label="Status">
                  <select
                    id="job-status"
                    value={form.status}
                    onChange={(event) => update("status", event.target.value)}
                  >
                    {JOB_STATUSES.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </Field>
              )}
              {showDateField ? (
                <Field id="job-applied-on" label="Date applied">
                  <input
                    id="job-applied-on"
                    type="date"
                    max={todayValue()}
                    value={form.applied_on}
                    onChange={(event) => update("applied_on", event.target.value)}
                  />
                </Field>
              ) : null}
              <Field id="job-resume" label="Resume version">
                <select id="job-resume" value={form.resume_id} onChange={(event) => update("resume_id", event.target.value)}>
                  <option value="">No resume</option>
                  {resumes.map((version) => (
                    <option key={version.id} value={version.id}>
                      {resumeChoice(version)}
                    </option>
                  ))}
                </select>
              </Field>
              <div className="jobs-wide">
                <Field id="job-description" label="Job description">
                  <textarea
                    id="job-description"
                    rows={10}
                    value={form.description}
                    onChange={(event) => update("description", event.target.value)}
                  />
                </Field>
              </div>
              <div className="jobs-wide">
                <Field id="job-notes" label="Notes">
                  <textarea id="job-notes" value={form.notes} onChange={(event) => update("notes", event.target.value)} />
                </Field>
              </div>
              <div className="jobs-actions jobs-wide">
                <Button type="submit">Save application</Button>
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => {
                    setForm(null);
                    setEditing(null);
                  }}
                >
                  Cancel
                </Button>
              </div>
            </form>
          ) : null}
        </div>

        {selected ? (
          <div className="jobs-detail">
            <h3>
              {selected.position} at {selected.company}
            </h3>
            <dl className="jobs-facts">
              <dt>Status</dt>
              <dd>{selected.status}</dd>
              <dt>Date applied</dt>
              <dd>{selected.applied_on ?? "Not applied yet"}</dd>
              {selected.company_address ? (
                <>
                  <dt>Company address</dt>
                  <dd>{selected.company_address}</dd>
                </>
              ) : null}
              {selected.type_of_work ? (
                <>
                  <dt>Type of work</dt>
                  <dd>{selected.type_of_work}</dd>
                </>
              ) : null}
              {selected.job_id ? (
                <>
                  <dt>Job ID</dt>
                  <dd>{selected.job_id}</dd>
                </>
              ) : null}
              {selected.found_at ? (
                <>
                  <dt>Where I found it</dt>
                  <dd>{selected.found_at}</dd>
                </>
              ) : null}
              {selected.link ? (
                <>
                  <dt>Link</dt>
                  <dd>
                    <a href={selected.link} target="_blank" rel="noopener noreferrer">
                      {selected.link}
                    </a>
                  </dd>
                </>
              ) : null}
              {selected.person_contacted ? (
                <>
                  <dt>Person contacted</dt>
                  <dd>{selected.person_contacted}</dd>
                </>
              ) : null}
              <dt>Resume version</dt>
              <dd>{selected.resume_name ?? "None"}</dd>
              {selected.notes ? (
                <>
                  <dt>Notes</dt>
                  <dd>{selected.notes}</dd>
                </>
              ) : null}
            </dl>

            <h4>Job description</h4>
            {selected.description ? (
              <div className="jobs-description">{selected.description}</div>
            ) : (
              <p className="hint">No job description saved.</p>
            )}

            <div className="jobs-status-change">
              <h4>Change status</h4>
              <Field id="job-new-status" label="New status">
                <select
                  id="job-new-status"
                  value={newStatus}
                  onChange={(event) => setNewStatus(event.target.value as JobStatus)}
                >
                  {JOB_STATUSES.filter((status) => status !== selected.status).map((status) => (
                    <option key={status} value={status}>
                      {status}
                    </option>
                  ))}
                </select>
              </Field>
              <Field id="job-status-date" label="Status date">
                <input
                  id="job-status-date"
                  type="date"
                  max={todayValue()}
                  value={statusDate}
                  onChange={(event) => setStatusDate(event.target.value)}
                />
              </Field>
              <div className="jobs-actions">
                <Button type="button" onClick={() => void handleStatusChange()}>
                  Change status
                </Button>
              </div>
            </div>

            <div className="jobs-history">
              <h4>Status history</h4>
              <ul>
                {selected.history.map((change) => (
                  <li key={change.id}>
                    {change.changed_on} · {change.status}
                  </li>
                ))}
              </ul>
            </div>

            {selected.status !== "Saved" ? (
              <p className="hint">Applications on the EDD record cannot be deleted.</p>
            ) : null}

            <div className="jobs-people">
              <h4>People at this company</h4>
              {selected.people.length === 0 ? (
                <p>No people from {selected.company} are saved in People.</p>
              ) : (
                <ul>
                  {selected.people.map((person) => (
                    <li key={person.id}>
                      <p>
                        <strong>{person.name}</strong>
                        {person.email ? (
                          <>
                            {" · "}
                            <a href={`mailto:${person.email}`}>{person.email}</a>
                          </>
                        ) : null}
                        {person.phone ? (
                          <>
                            {" · "}
                            <a href={`tel:${person.phone}`}>{person.phone}</a>
                          </>
                        ) : null}
                      </p>
                      {person.next_follow_up ? (
                        <p>Next follow-up: {person.next_follow_up}</p>
                      ) : followUpFor === person.id ? (
                        <div className="jobs-follow-up">
                          <div className="jobs-actions">
                            {FOLLOW_UP_CHOICES.map(([value, text, days]) => (
                              <Button
                                key={value}
                                type="button"
                                variant={followUpChoice === value ? "primary" : "secondary"}
                                onClick={() => {
                                  setFollowUpChoice(value);
                                  setFollowUpOn(addDays(todayValue(), days));
                                }}
                              >
                                {text}
                              </Button>
                            ))}
                          </div>
                          <Field id={`job-follow-up-date-${person.id}`} label="Follow-up date">
                            <input
                              id={`job-follow-up-date-${person.id}`}
                              type="date"
                              min={todayValue()}
                              value={followUpOn}
                              onChange={(event) => {
                                setFollowUpChoice("");
                                setFollowUpOn(event.target.value);
                              }}
                            />
                          </Field>
                          <div className="jobs-actions">
                            <Button type="button" onClick={() => void handleFollowUp(person)}>
                              Save follow-up
                            </Button>
                            <Button type="button" variant="secondary" onClick={() => setFollowUpFor(null)}>
                              Cancel follow-up
                            </Button>
                          </div>
                        </div>
                      ) : (
                        <Button type="button" variant="secondary" onClick={() => startFollowUp(person)}>
                          Add follow-up for {person.name}
                        </Button>
                      )}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
