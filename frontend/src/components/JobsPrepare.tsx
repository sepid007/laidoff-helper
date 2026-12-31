import { useRef, useState } from "react";
import {
  AgentRequestError,
  AgentRun,
  AgentStatus,
  JobApplication,
  JobApplicationInput,
  PrepareResult,
  PreparedFieldName,
  prepareApplication,
  updateApplication,
} from "../api";
import { NOT_SET_UP, RunSteps } from "./JobsAgent";
import Button from "./shared/Button";
import Field from "./shared/Field";
import StatusMessage from "./shared/StatusMessage";

export const FIELD_LABELS: Record<PreparedFieldName, string> = {
  company: "Company",
  company_address: "Company address",
  position: "Position",
  type_of_work: "Type of work",
  job_id: "Job ID",
  found_at: "Where I found it",
  link: "Link",
  description: "Job description",
};

const UNREADABLE = "We couldn't read that link. Paste the job description text instead.";

type Props = {
  status: AgentStatus;
  application?: JobApplication | null;
  onFields?: (result: PrepareResult) => void;
  onSaved?: () => void | Promise<void>;
};

function inputFrom(application: JobApplication): JobApplicationInput {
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
    resume_id: application.resume_id ?? null,
  };
}

export default function JobsPrepare({ status, application = null, onFields, onSaved }: Props) {
  const idPrefix = application ? `prepare-${application.id}` : "prepare-new";
  const [input, setInput] = useState("");
  const [preparing, setPreparing] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [result, setResult] = useState<PrepareResult | null>(null);
  const [chosen, setChosen] = useState<Set<PreparedFieldName>>(new Set());
  const [lastRun, setLastRun] = useState<AgentRun | null>(null);
  const [showLog, setShowLog] = useState(false);
  const [instructionLines, setInstructionLines] = useState<string[]>([]);
  const controller = useRef<AbortController | null>(null);

  async function handlePrepare(safetyConfirmed = false) {
    setError("");
    setNotice("");
    setResult(null);
    if (!safetyConfirmed) {
      setInstructionLines([]);
    }
    const value = input.trim();
    if (!value) {
      setError("Paste a job link or the job description text.");
      return;
    }
    const isLink = /^https?:\/\//i.test(value);
    const current = new AbortController();
    controller.current = current;
    setPreparing(true);
    try {
      const prepared = await prepareApplication(
        {
          ...(isLink ? { link: value } : { text: value }),
          ...(application ? { application_id: application.id } : {}),
          ...(safetyConfirmed ? { safety_confirmed: true } : {}),
        },
        current.signal,
      );
      setLastRun(prepared.run);
      setShowLog(false);
      if (prepared.link_unreadable) {
        setError(prepared.message ?? UNREADABLE);
        setInput("");
        return;
      }
      setInput("");
      if (application) {
        setResult(prepared);
        setChosen(new Set());
      } else {
        onFields?.(prepared);
      }
    } catch (err) {
      if (!current.signal.aborted) {
        if (err instanceof AgentRequestError && err.instructionLines.length > 0) {
          setInstructionLines(err.instructionLines);
        } else {
          setError(err instanceof Error ? err.message : "Could not prepare the application");
        }
      }
    } finally {
      if (controller.current === current) {
        controller.current = null;
        setPreparing(false);
      }
    }
  }

  function handleCancel() {
    controller.current?.abort();
    controller.current = null;
    setPreparing(false);
    setNotice("Prepare cancelled. Nothing was saved.");
  }

  function toggle(field: PreparedFieldName) {
    setChosen((current) => {
      const next = new Set(current);
      if (next.has(field)) {
        next.delete(field);
      } else {
        next.add(field);
      }
      return next;
    });
  }

  async function handleConfirm() {
    if (!application || !result) {
      return;
    }
    setError("");
    const picked = result.differences.filter((difference) => chosen.has(difference.field));
    if (picked.length === 0) {
      setError("Choose at least one prepared value to use.");
      return;
    }
    const payload: JobApplicationInput = { ...inputFrom(application), prepare_run_id: result.run.id };
    for (const difference of picked) {
      payload[difference.field] = difference.prepared ?? "";
    }
    try {
      await updateApplication(application.id, payload);
      setResult(null);
      await onSaved?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save the prepared values");
    }
  }

  const heading = application ? <h4>Compare with the job post</h4> : <h3>Prepare an application</h3>;

  if (!status.writing) {
    return (
      <section className="agent-prepare">
        {heading}
        <StatusMessage kind="notice" message={NOT_SET_UP} />
      </section>
    );
  }

  return (
    <section className="agent-prepare">
      {heading}
      <p className="hint">
        Paste a job link or the job description. The agent fills in the fields, and nothing is saved until you
        confirm.
      </p>
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {preparing ? <StatusMessage kind="loading" message="Preparing the application…" /> : null}
      {instructionLines.length > 0 ? (
        <div className="agent-confirm" role="alertdialog" aria-label="Instruction-like lines in this posting">
          <h5>Instruction-like lines in this posting</h5>
          <ul>
            {instructionLines.map((line) => (
              <li key={line}>
                <blockquote className="agent-quote">{line}</blockquote>
              </li>
            ))}
          </ul>
          <div className="jobs-actions">
            <Button type="button" onClick={() => void handlePrepare(true)}>
              Continue
            </Button>
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                setInstructionLines([]);
                setNotice("Stopped. The posting text was left unchanged.");
              }}
            >
              Stop
            </Button>
          </div>
        </div>
      ) : null}
      <Field id={`${idPrefix}-input`} label="Job link or job description">
        <textarea
          id={`${idPrefix}-input`}
          rows={4}
          value={input}
          disabled={preparing}
          onChange={(event) => setInput(event.target.value)}
        />
      </Field>
      <div className="jobs-actions">
        <Button type="button" disabled={preparing} onClick={() => void handlePrepare()}>
          {preparing ? "Preparing…" : "Prepare"}
        </Button>
        {preparing ? (
          <Button type="button" variant="secondary" onClick={handleCancel}>
            Cancel
          </Button>
        ) : null}
      </div>

      {result ? (
        result.differences.length === 0 ? (
          <StatusMessage kind="notice" message="The prepared fields match what is saved." />
        ) : (
          <div className="agent-differences">
            <p className="hint">Check the values to use. Nothing is saved until you confirm.</p>
            <div className="jobs-table-wrap">
              <table className="jobs-table">
                <thead>
                  <tr>
                    <th>Field</th>
                    <th>Saved</th>
                    <th>Prepared</th>
                    <th>Use prepared value</th>
                  </tr>
                </thead>
                <tbody>
                  {result.differences.map((difference) => (
                    <tr key={difference.field}>
                      <td data-label="Field">{FIELD_LABELS[difference.field]}</td>
                      <td data-label="Saved">
                        <div className="agent-diff-value">{difference.saved || "Empty"}</div>
                      </td>
                      <td data-label="Prepared">
                        <div className="agent-diff-value">{difference.prepared || "Empty"}</div>
                      </td>
                      <td data-label="Use prepared value">
                        <label className="jobs-week-choice">
                          <input
                            type="checkbox"
                            checked={chosen.has(difference.field)}
                            onChange={() => toggle(difference.field)}
                          />
                          <span>
                            Use prepared value
                            <span className="visually-hidden"> for {FIELD_LABELS[difference.field]}</span>
                          </span>
                        </label>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="jobs-actions">
              <Button type="button" onClick={() => void handleConfirm()}>
                Confirm
              </Button>
              <Button type="button" variant="secondary" onClick={() => setResult(null)}>
                Discard
              </Button>
            </div>
          </div>
        )
      ) : null}

      {lastRun ? (
        <div>
          <Button type="button" variant="secondary" aria-expanded={showLog} onClick={() => setShowLog((open) => !open)}>
            What the agent did
          </Button>
          {showLog ? <RunSteps run={lastRun} /> : null}
        </div>
      ) : null}
    </section>
  );
}
