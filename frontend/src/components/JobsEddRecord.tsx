import { FormEvent, useEffect, useState } from "react";
import {
  CertificationSetting,
  EddField,
  EddRow,
  EddWeek,
  WorkActivityInput,
  createActivity,
  deleteActivity,
  downloadEddExport,
  getCertification,
  getEddRecord,
  saveCertification,
  updateActivity,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import StatusMessage from "./shared/StatusMessage";

type Props = {
  onOpenApplication?: (id: string) => void;
};

type ActivityForm = {
  activity_on: string;
  company: string;
  company_address: string;
  person_contacted: string;
  type_of_work: string;
  result: string;
};

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MYEDD_URL = "https://myedd.edd.ca.gov/";
const COLUMNS: { key: EddField | "date"; label: string }[] = [
  { key: "date", label: "Date" },
  { key: "company", label: "Company" },
  { key: "company_address", label: "Address" },
  { key: "person_contacted", label: "Person contacted" },
  { key: "type_of_work", label: "Type of work" },
  { key: "result", label: "Result" },
];

function todayValue() {
  return new Date().toLocaleDateString("en-CA");
}

function pretty(value: string) {
  const [year, month, day] = value.split("-").map(Number);
  return `${MONTHS[month - 1]} ${day}, ${year}`;
}

function blankActivity(): ActivityForm {
  return {
    activity_on: todayValue(),
    company: "",
    company_address: "",
    person_contacted: "",
    type_of_work: "",
    result: "",
  };
}

function rowName(row: EddRow) {
  return row.company || row.date;
}

export default function JobsEddRecord({ onOpenApplication }: Props) {
  const [weeks, setWeeks] = useState<EddWeek[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [chosen, setChosen] = useState<string[]>([]);
  const [activity, setActivity] = useState<ActivityForm | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [certification, setCertification] = useState<CertificationSetting | null>(null);
  const [wantsReminder, setWantsReminder] = useState(false);
  const [firstOn, setFirstOn] = useState("");
  const [exporting, setExporting] = useState(false);

  async function loadWeeks() {
    const next = await getEddRecord();
    setWeeks(next);
    setChosen((current) => current.filter((start) => next.some((week) => week.week_start === start)));
  }

  async function load() {
    setError("");
    try {
      const [, setting] = await Promise.all([loadWeeks(), getCertification()]);
      setCertification(setting);
      setWantsReminder(setting.enabled);
      setFirstOn(setting.first_on ?? "");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load the EDD record");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  function toggleWeek(start: string) {
    setChosen((current) => (current.includes(start) ? current.filter((item) => item !== start) : [...current, start]));
  }

  async function handleExport(format: "csv" | "pdf") {
    setError("");
    setNotice("");
    setExporting(true);
    try {
      const blob = await downloadEddExport(format, chosen);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `work-search-record.${format}`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not export the record");
    } finally {
      setExporting(false);
    }
  }

  function startAdd() {
    setNotice("");
    setEditingId(null);
    setActivity(blankActivity());
  }

  function startEdit(row: EddRow) {
    setNotice("");
    setEditingId(row.source_id);
    setActivity({
      activity_on: row.date,
      company: row.company ?? "",
      company_address: row.company_address ?? "",
      person_contacted: row.person_contacted ?? "",
      type_of_work: row.type_of_work ?? "",
      result: row.result ?? "",
    });
  }

  function updateActivityForm(key: keyof ActivityForm, value: string) {
    setActivity((current) => (current ? { ...current, [key]: value } : current));
  }

  async function handleSaveActivity(event: FormEvent) {
    event.preventDefault();
    if (!activity) {
      return;
    }
    setError("");
    setNotice("");
    if (!activity.activity_on) {
      setError("Date is required");
      return;
    }
    if (activity.activity_on > todayValue()) {
      setError("Date cannot be in the future");
      return;
    }
    const payload: WorkActivityInput = { ...activity };
    try {
      if (editingId) {
        await updateActivity(editingId, payload);
        setNotice("Activity updated.");
      } else {
        await createActivity(payload);
        setNotice("Activity saved.");
      }
      setActivity(null);
      setEditingId(null);
      await loadWeeks();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save activity");
    }
  }

  async function handleDeleteActivity(row: EddRow) {
    if (!window.confirm(`Delete the activity ${rowName(row)}?`)) {
      return;
    }
    setError("");
    setNotice("");
    try {
      await deleteActivity(row.source_id);
      setNotice("Activity deleted.");
      await loadWeeks();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete activity");
    }
  }

  async function handleTurnOn() {
    setError("");
    setNotice("");
    if (!firstOn) {
      setError("Choose the first reminder date");
      return;
    }
    if (firstOn < todayValue()) {
      setError("The first reminder date must be today or later");
      return;
    }
    try {
      setCertification(await saveCertification(true, firstOn));
      setNotice("Certification reminder saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save the reminder");
    }
  }

  async function handleReminderToggle(checked: boolean) {
    setError("");
    setNotice("");
    setWantsReminder(checked);
    if (checked || !certification?.enabled) {
      return;
    }
    try {
      setCertification(await saveCertification(false));
      setNotice("Certification reminder turned off.");
    } catch (err) {
      setWantsReminder(true);
      setError(err instanceof Error ? err.message : "Could not turn off the reminder");
    }
  }

  function cell(row: EddRow, key: EddField | "date") {
    if (key === "date") {
      return row.date;
    }
    const value = row[key];
    return value ? value : <span className="jobs-missing">Missing</span>;
  }

  const enabled = Boolean(certification?.enabled);

  return (
    <div className="jobs-tab jobs-edd">
      {loading ? <StatusMessage kind="loading" message="Loading EDD record..." /> : null}
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      <p className="hint">
        Weeks run Sunday through Saturday. Saved jobs are not included in this record. LaidOff Helper never sends
        anything to EDD.
      </p>

      <div className="jobs-actions">
        <Button type="button" onClick={startAdd}>
          Add activity
        </Button>
        <Button type="button" variant="secondary" disabled={chosen.length === 0 || exporting} onClick={() => void handleExport("pdf")}>
          Export PDF
        </Button>
        <Button type="button" variant="secondary" disabled={chosen.length === 0 || exporting} onClick={() => void handleExport("csv")}>
          Export CSV
        </Button>
      </div>

      {activity ? (
        <form className="jobs-form jobs-activity-form" onSubmit={(event) => void handleSaveActivity(event)}>
          <h3>{editingId ? "Edit activity" : "Add activity"}</h3>
          <Field id="activity-date" label="Date">
            <input
              id="activity-date"
              type="date"
              max={todayValue()}
              value={activity.activity_on}
              onChange={(event) => updateActivityForm("activity_on", event.target.value)}
            />
          </Field>
          <Field id="activity-company" label="Company or place">
            <input
              id="activity-company"
              value={activity.company}
              onChange={(event) => updateActivityForm("company", event.target.value)}
            />
          </Field>
          <Field id="activity-address" label="Address">
            <input
              id="activity-address"
              value={activity.company_address}
              onChange={(event) => updateActivityForm("company_address", event.target.value)}
            />
          </Field>
          <Field id="activity-person" label="Person contacted">
            <input
              id="activity-person"
              value={activity.person_contacted}
              onChange={(event) => updateActivityForm("person_contacted", event.target.value)}
            />
          </Field>
          <Field id="activity-type" label="Type of work">
            <input
              id="activity-type"
              value={activity.type_of_work}
              onChange={(event) => updateActivityForm("type_of_work", event.target.value)}
            />
          </Field>
          <Field id="activity-result" label="Result">
            <input
              id="activity-result"
              value={activity.result}
              onChange={(event) => updateActivityForm("result", event.target.value)}
            />
          </Field>
          <div className="jobs-actions jobs-wide">
            <Button type="submit">Save activity</Button>
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                setActivity(null);
                setEditingId(null);
              }}
            >
              Cancel
            </Button>
          </div>
        </form>
      ) : null}

      {!loading && !error && weeks.length === 0 ? (
        <StatusMessage kind="empty" message="There is no work-search activity yet." />
      ) : null}

      {weeks.map((week) => {
        const heading = `Week of ${pretty(week.week_start)} to ${pretty(week.week_end)}`;
        return (
          <section key={week.week_start} className="jobs-week" aria-label={heading}>
            <div className="jobs-week-header">
              <h3>{heading}</h3>
              <label className="jobs-week-choice">
                <input
                  type="checkbox"
                  aria-label={`Choose week of ${pretty(week.week_start)} for export`}
                  checked={chosen.includes(week.week_start)}
                  onChange={() => toggleWeek(week.week_start)}
                />
                <span>Include in export</span>
              </label>
            </div>
            {week.rows.length === 0 ? (
              <p>No work-search activity this week.</p>
            ) : (
              <div className="jobs-table-wrap">
                <table className="jobs-table">
                  <thead>
                    <tr>
                      {COLUMNS.map((column) => (
                        <th key={column.key}>{column.label}</th>
                      ))}
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {week.rows.map((row) => (
                      <tr key={`${row.source}-${row.source_id}-${row.date}`}>
                        {COLUMNS.map((column) => (
                          <td key={column.key} data-label={column.label}>
                            {cell(row, column.key)}
                          </td>
                        ))}
                        <td className="jobs-row-actions" data-label="Actions">
                          {row.source === "activity" ? (
                            <>
                              <Button type="button" variant="secondary" onClick={() => startEdit(row)}>
                                Edit<span className="visually-hidden"> activity {rowName(row)}</span>
                              </Button>
                              <Button type="button" variant="danger" onClick={() => void handleDeleteActivity(row)}>
                                Delete<span className="visually-hidden"> activity {rowName(row)}</span>
                              </Button>
                            </>
                          ) : (
                            <Button
                              type="button"
                              variant="secondary"
                              onClick={() => onOpenApplication?.(row.source_id)}
                            >
                              Open<span className="visually-hidden"> application {rowName(row)}</span>
                            </Button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        );
      })}

      <section className="jobs-certification" aria-label="Certification reminder">
        <h3>Certification reminder</h3>
        <label className="jobs-week-choice" htmlFor="certification-enabled">
          <input
            id="certification-enabled"
            type="checkbox"
            checked={wantsReminder}
            onChange={(event) => void handleReminderToggle(event.target.checked)}
          />
          <span>Remind me every two weeks to certify</span>
        </label>
        {wantsReminder ? (
          <div className="jobs-certification-form">
            <Field id="certification-first-on" label={enabled ? "Change first reminder date" : "First reminder date"}>
              <input
                id="certification-first-on"
                type="date"
                min={todayValue()}
                value={firstOn}
                onChange={(event) => setFirstOn(event.target.value)}
              />
            </Field>
            <div className="jobs-actions">
              <Button type="button" onClick={() => void handleTurnOn()}>
                {enabled ? "Save reminder date" : "Turn on reminder"}
              </Button>
            </div>
          </div>
        ) : null}
        {enabled && certification ? (
          <div>
            <p>Next reminders:</p>
            <ul className="jobs-upcoming">
              {certification.upcoming.slice(0, 4).map((value) => (
                <li key={value}>{value}</li>
              ))}
            </ul>
            <p>These reminders are on your Calendar.</p>
          </div>
        ) : null}
        <p>
          <a href={certification?.myedd_url ?? MYEDD_URL} target="_blank" rel="noopener noreferrer">
            Open myEDD
          </a>
        </p>
      </section>
    </div>
  );
}
