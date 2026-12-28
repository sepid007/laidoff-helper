import { KeyboardEvent, useEffect, useRef, useState } from "react";
import {
  ChecklistTask,
  addTask,
  appendNote,
  deleteTask,
  getChecklist,
  patchTask,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";

const STATUS_LABELS: Record<ChecklistTask["status"], string> = {
  not_started: "Not started",
  in_progress: "In progress",
  done: "Done",
};

function formatChangedDate(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return "";
  }
  return date.toLocaleDateString();
}

export default function Checklist() {
  const [tasks, setTasks] = useState<ChecklistTask[]>([]);
  const [title, setTitle] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [restriction, setRestriction] = useState("");
  const [noteDrafts, setNoteDrafts] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [loadFailed, setLoadFailed] = useState(false);
  const [busy, setBusy] = useState(false);
  const adding = useRef(false);
  const noting = useRef<Record<string, boolean>>({});
  const entryInput = useRef<HTMLInputElement>(null);

  async function refresh() {
    setTasks(await getChecklist());
  }

  function clearFeedback() {
    setError("");
    setNotice("");
    setRestriction("");
    setLoadFailed(false);
  }

  async function load() {
    setLoading(true);
    setLoadFailed(false);
    setError("");
    try {
      await refresh();
    } catch (err) {
      setLoadFailed(true);
      setError(err instanceof Error ? err.message : "Could not load checklist");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function handleEntryKey(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key !== "Enter") {
      return;
    }
    event.preventDefault();
    if (adding.current) {
      return;
    }
    clearFeedback();
    const cleaned = title.trim();
    if (!cleaned) {
      setError("Task name is required");
      return;
    }
    adding.current = true;
    setBusy(true);
    try {
      await addTask(cleaned);
      setTitle("");
      setNotice("Task added.");
      await refresh();
      entryInput.current?.focus();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add task");
    } finally {
      adding.current = false;
      setBusy(false);
    }
  }

  async function handleStatus(task: ChecklistTask, status: ChecklistTask["status"]) {
    clearFeedback();
    if (status === task.status) {
      return;
    }
    if (task.status === "done" && status === "in_progress") {
      setRestriction("A done task cannot be changed to in progress");
      setTasks((current) => current.map((item) => (item.id === task.id ? task : item)));
      return;
    }
    setBusy(true);
    try {
      const updated = await patchTask(task.id, status);
      setTasks((current) => current.map((item) => (item.id === task.id ? updated : item)));
      setNotice("Status updated.");
    } catch (err) {
      setTasks((current) => current.map((item) => (item.id === task.id ? task : item)));
      const message = err instanceof Error ? err.message : "Could not update task";
      if (message === "A done task cannot be changed to in progress") {
        setRestriction(message);
      } else {
        setError(message);
      }
    } finally {
      setBusy(false);
    }
  }

  async function handleNote(task: ChecklistTask) {
    if (noting.current[task.id]) {
      return;
    }
    clearFeedback();
    const cleaned = (noteDrafts[task.id] ?? "").trim();
    if (!cleaned) {
      setError("Note is required");
      return;
    }
    noting.current[task.id] = true;
    setBusy(true);
    try {
      const updated = await appendNote(task.id, cleaned);
      setTasks((current) => current.map((item) => (item.id === task.id ? updated : item)));
      setNoteDrafts((current) => ({ ...current, [task.id]: "" }));
      setNotice("Note added.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add note");
    } finally {
      noting.current[task.id] = false;
      setBusy(false);
    }
  }

  async function handleDelete(task: ChecklistTask) {
    clearFeedback();
    if (task.status === "done") {
      setRestriction("A done task cannot be removed");
      return;
    }
    setBusy(true);
    try {
      await deleteTask(task.id);
      setNotice("Task removed.");
      await refresh();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Could not remove task";
      if (message === "A done task cannot be removed") {
        setRestriction(message);
      } else {
        setError(message);
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div id="checklist" className="checklist-section">
      <PageHeader
        title="First-week checklist"
        description="Type a task in the top row and press Enter."
      />
      {loading ? <StatusMessage kind="loading" message="Loading checklist..." /> : null}
      {busy ? <StatusMessage kind="loading" message="Saving checklist..." /> : null}
      {restriction ? (
        <StatusMessage kind="restriction" className="restriction" message={restriction} />
      ) : null}
      {error ? (
        <StatusMessage
          kind="error"
          className="error checklist-error"
          message={error}
          onRetry={
            loadFailed
              ? () => {
                  void load();
                }
              : undefined
          }
        />
      ) : null}
      {notice ? <StatusMessage kind="notice" className="checklist-notice" message={notice} /> : null}
      {!loading && !loadFailed && tasks.length === 0 ? (
        <StatusMessage kind="empty" message="No tasks yet." />
      ) : null}
      <Table className="checklist-grid" wrapClassName="checklist-grid-wrap">
        <thead>
          <tr>
            <th scope="col">Task</th>
            <th scope="col">Status</th>
            <th scope="col">Last changed</th>
            <th scope="col">Notes</th>
            <th scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr className="entry-row">
            <td data-label="Task">
              <Field id="task-title" label="New task">
              <input
                id="task-title"
                ref={entryInput}
                value={title}
                placeholder="Add a task and press Enter"
                onChange={(event) => setTitle(event.target.value)}
                onKeyDown={handleEntryKey}
              />
              </Field>
            </td>
            <td data-label="Status">Not started</td>
            <td data-label="Last changed" />
            <td data-label="Notes" />
            <td data-label="Actions" />
          </tr>
          {tasks.map((task) => (
            <tr key={task.id} className={task.status === "done" ? "task-row task-row-done" : "task-row"}>
              <td data-label="Task">
                <span className={task.status === "done" ? "task-done" : undefined}>{task.title}</span>
              </td>
              <td data-label="Status">
                <select
                  aria-label={`Status for ${task.title}`}
                  value={task.status}
                  onChange={(event) =>
                    handleStatus(task, event.target.value as ChecklistTask["status"])
                  }
                >
                  {(Object.keys(STATUS_LABELS) as ChecklistTask["status"][]).map((status) => (
                    <option key={status} value={status}>
                      {STATUS_LABELS[status]}
                    </option>
                  ))}
                </select>
              </td>
              <td className="last-changed" data-label="Last changed">{formatChangedDate(task.updated_at)}</td>
              <td className="notes-cell" data-label="Notes">
                {(task.notes ?? []).length > 0 ? (
                  <ul className="note-list">
                    {(task.notes ?? []).map((note) => (
                      <li key={note.id}>{note.body}</li>
                    ))}
                  </ul>
                ) : (
                  <StatusMessage kind="empty" message="No notes yet." />
                )}
                <div className="note-entry">
                  <input
                    className="note-input"
                    aria-label={`New note for ${task.title}`}
                    value={noteDrafts[task.id] ?? ""}
                    placeholder="Add a note and press Enter"
                    onChange={(event) =>
                      setNoteDrafts((current) => ({ ...current, [task.id]: event.target.value }))
                    }
                    onKeyDown={(event) => {
                      if (event.key === "Enter") {
                        event.preventDefault();
                        void handleNote(task);
                      }
                    }}
                  />
                </div>
              </td>
              <td data-label="Actions">
                {task.origin === "custom" ? (
                  <Button
                    type="button"
                    variant="danger"
                    onClick={() => handleDelete(task)}
                  >
                    Remove
                  </Button>
                ) : null}
              </td>
            </tr>
          ))}
        </tbody>
      </Table>
    </div>
  );
}
