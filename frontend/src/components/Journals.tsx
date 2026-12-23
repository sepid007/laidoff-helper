import { FormEvent, useEffect, useState } from "react";
import {
  Journal,
  getJournalStatus,
  listJournals,
  resetJournals,
  saveJournal,
  setupJournals,
  unlockJournals,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import Panel from "./shared/Panel";
import StatusMessage from "./shared/StatusMessage";

const MAX_WORDS = 1000;

function today() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

function wordCount(body: string) {
  const cleaned = body.trim();
  return cleaned ? cleaned.split(/\s+/).length : 0;
}

export default function Journals() {
  const [configured, setConfigured] = useState(false);
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [journals, setJournals] = useState<Journal[]>([]);
  const [entryDate, setEntryDate] = useState(today());
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function loadStatus() {
    setLoading(true);
    setError("");
    try {
      const status = await getJournalStatus();
      setConfigured(status.configured);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load journals");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadStatus();
  }, []);

  async function openJournals(nextToken: string) {
    const saved = await listJournals(nextToken);
    setJournals(saved);
    setToken(nextToken);
    setConfigured(true);
    setPassword("");
    setConfirm("");
    const current = saved.find((item) => item.entry_date === entryDate);
    setBody(current?.body ?? "");
  }

  async function handleUnlock(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    if (!password.trim()) {
      setError("Journal password is required");
      return;
    }
    if (!configured && password !== confirm) {
      setError("The journal passwords do not match");
      return;
    }
    setBusy(true);
    try {
      const nextToken = configured ? await unlockJournals(password) : await setupJournals(password);
      await openJournals(nextToken);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not unlock journals");
    } finally {
      setBusy(false);
    }
  }

  async function handleSave(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    const cleaned = body.trim();
    if (!cleaned) {
      setError("Journal text is required");
      return;
    }
    if (wordCount(cleaned) > MAX_WORDS) {
      setError("A journal can have up to 1,000 words.");
      return;
    }
    setBusy(true);
    try {
      const saved = await saveJournal(token, entryDate, cleaned);
      setJournals((current) =>
        [saved, ...current.filter((item) => item.entry_date !== saved.entry_date)].sort((left, right) =>
          right.entry_date.localeCompare(left.entry_date),
        ),
      );
      setBody(saved.body);
      setNotice("Journal saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save journal");
    } finally {
      setBusy(false);
    }
  }

  function lock() {
    setToken("");
    setJournals([]);
    setBody("");
    setPassword("");
    setConfirm("");
    setError("");
    setNotice("");
  }

  async function handleReset() {
    if (!window.confirm("Erase all journals and set a new password?")) {
      return;
    }
    setError("");
    setNotice("");
    try {
      await resetJournals();
      lock();
      setConfigured(false);
      setNotice("Journals were erased.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not reset journals");
    }
  }

  function chooseDate(value: string) {
    setEntryDate(value);
    const current = journals.find((item) => item.entry_date === value);
    setBody(current?.body ?? "");
  }

  return (
    <Panel id="journals" title="Journals" className="journals-panel">
      {loading ? <StatusMessage kind="loading" message="Loading journals..." /> : null}
      {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {!loading && !token ? (
        <form onSubmit={handleUnlock}>
          <p className="hint">
            {configured ? "Journals are locked" : "Set a journal password"}
          </p>
          <Field id="journal-password" label="Journal password">
            <input
              id="journal-password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </Field>
          {!configured ? (
            <Field id="journal-password-confirm" label="Confirm journal password">
              <input
                id="journal-password-confirm"
                type="password"
                value={confirm}
                onChange={(event) => setConfirm(event.target.value)}
              />
            </Field>
          ) : null}
          <Button type="submit" disabled={busy}>
            {configured ? "Unlock journals" : "Set journal password"}
          </Button>
          {configured ? (
            <Button type="button" variant="secondary" onClick={() => void handleReset()}>
              Erase journals and set a new password
            </Button>
          ) : null}
        </form>
      ) : null}
      {token ? (
        <div>
          <form onSubmit={handleSave}>
            <Field id="journal-date" label="Date">
              <input
                id="journal-date"
                type="date"
                value={entryDate}
                onChange={(event) => chooseDate(event.target.value)}
              />
            </Field>
            <Field id="journal-body" label={`Journal (${wordCount(body)} / 1,000 words)`}>
              <textarea
                id="journal-body"
                rows={6}
                value={body}
                onChange={(event) => setBody(event.target.value)}
              />
            </Field>
            <Button type="submit" disabled={busy}>
              Save journal
            </Button>
            <Button type="button" variant="secondary" onClick={lock}>
              Lock journals
            </Button>
          </form>
          {journals.length === 0 ? (
            <StatusMessage kind="empty" message="No journals yet." />
          ) : (
            <ul className="journal-list">
              {journals.map((journal) => (
                <li key={journal.entry_date}>
                  <button
                    type="button"
                    className="button secondary"
                    onClick={() => chooseDate(journal.entry_date)}
                  >
                    {journal.entry_date}
                  </button>
                  <p>{journal.body}</p>
                </li>
              ))}
            </ul>
          )}
        </div>
      ) : null}
    </Panel>
  );
}
