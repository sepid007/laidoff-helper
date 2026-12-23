import { KeyboardEvent, useEffect, useRef, useState } from "react";
import {
  ChecklistTask,
  addTask,
  appendNote,
  deleteTask,
  getChecklist,
  patchTask,
} from "../api";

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
  }

  useEffect(() => {
    refresh().catch((err) => {
      setError(err instanceof Error ? err.message : "Could not load checklist");
    });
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
    try {
      const updated = await appendNote(task.id, cleaned);
      setTasks((current) => current.map((item) => (item.id === task.id ? updated : item)));
      setNoteDrafts((current) => ({ ...current, [task.id]: "" }));
      setNotice("Note added.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add note");
    } finally {
      noting.current[task.id] = false;
    }
  }

  async function handleDelete(task: ChecklistTask) {
    clearFeedback();
    if (task.status === "done") {
      setRestriction("A done task cannot be removed");
      return;
    }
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
    }
  }

  return (
    <section>
      <h2>First-week checklist</h2>
      <p className="hint">Type a task in the top row and press Enter.</p>
      {restriction ? (
        <p className="restriction" role="alert">
          {restriction}
        </p>
      ) : null}
      {error ? (
        <p className="error checklist-error" role="alert">
          {error}
        </p>
      ) : null}
      {notice ? <p className="checklist-notice">{notice}</p> : null}
      <div className="checklist-grid-wrap">
      <table className="checklist-grid">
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
            <td>
              <label className="visually-hidden" htmlFor="task-title">
                New task
              </label>
              <input
                id="task-title"
                ref={entryInput}
                value={title}
                placeholder="Add a task and press Enter"
                onChange={(event) => setTitle(event.target.value)}
                onKeyDown={handleEntryKey}
              />
            </td>
            <td>Not started</td>
            <td />
            <td />
            <td />
          </tr>
          {tasks.map((task) => (
            <tr key={task.id} className={task.status === "done" ? "task-row task-row-done" : "task-row"}>
              <td>
                <span className={task.status === "done" ? "task-done" : undefined}>{task.title}</span>
              </td>
              <td>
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
              <td className="last-changed">{formatChangedDate(task.updated_at)}</td>
              <td className="notes-cell">
                {(task.notes ?? []).length > 0 ? (
                  <ul className="note-list">
                    {(task.notes ?? []).map((note) => (
                      <li key={note.id}>{note.body}</li>
                    ))}
                  </ul>
                ) : null}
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
              <td>
                {task.origin === "custom" ? (
                  <button
                    type="button"
                    className="danger"
                    onClick={() => handleDelete(task)}
                  >
                    Remove
                  </button>
                ) : null}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </section>
  );
}
