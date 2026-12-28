import { FormEvent, useEffect, useRef, useState } from "react";
import {
  Journal,
  deleteJournal,
  getJournalStatus,
  listJournals,
  resetJournals,
  saveJournal,
  setupJournals,
  unlockJournals,
} from "../api";
import Button from "./shared/Button";
import Dictation from "./shared/Dictation";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusMessage from "./shared/StatusMessage";

const MAX_WORDS = 1000;

type Props = {
  active?: boolean;
};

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

export default function Journals({ active = true }: Props) {
  const [configured, setConfigured] = useState(false);
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [journals, setJournals] = useState<Journal[]>([]);
  const [entryDate, setEntryDate] = useState(today());
  const [openedOn, setOpenedOn] = useState(today());
  const [localToday, setLocalToday] = useState(today());
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const journalsRef = useRef<Journal[]>([]);
  const draftsRef = useRef<Record<string, string>>({});
  const entryDateRef = useRef(entryDate);
  const bodyRef = useRef("");
  const wasActive = useRef(active);

  function remember(next: Journal[]) {
    journalsRef.current = next;
    setJournals(next);
  }

  function storeEntry(saved: Journal | null, date: string) {
    const rest = journalsRef.current.filter((item) => item.entry_date !== date);
    const next = saved ? [saved, ...rest] : rest;
    next.sort((left, right) => right.entry_date.localeCompare(left.entry_date));
    remember(next);
  }

  function textFor(date: string) {
    if (date in draftsRef.current) {
      return draftsRef.current[date];
    }
    return journalsRef.current.find((item) => item.entry_date === date)?.body ?? "";
  }

  function showDate(date: string) {
    entryDateRef.current = date;
    bodyRef.current = textFor(date);
    setEntryDate(date);
    setBody(bodyRef.current);
  }

  function openToday() {
    const day = today();
    setOpenedOn(day);
    setLocalToday(day);
    showDate(day);
  }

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

  useEffect(() => {
    const onVisibility = () => {
      if (document.visibilityState === "visible") {
        setLocalToday(today());
      }
    };
    document.addEventListener("visibilitychange", onVisibility);
    const clock = window.setInterval(() => setLocalToday(today()), 30_000);
    return () => {
      document.removeEventListener("visibilitychange", onVisibility);
      window.clearInterval(clock);
    };
  }, []);

  useEffect(() => {
    if (!wasActive.current && active) {
      openToday();
    }
    wasActive.current = active;
  }, [active]);

  async function openJournals(nextToken: string) {
    const saved = await listJournals(nextToken);
    remember(saved);
    setToken(nextToken);
    setConfigured(true);
    setPassword("");
    setConfirm("");
    openToday();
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

  function changeBody(nextBody: string) {
    const day = today();
    setLocalToday(day);
    if (entryDateRef.current > day) {
      setError("Journals cannot be written for a future date.");
      return;
    }
    draftsRef.current[entryDateRef.current] = nextBody;
    bodyRef.current = nextBody;
    setBody(nextBody);
    if (wordCount(nextBody) > MAX_WORDS) {
      setError("A journal can have up to 1,000 words.");
      return;
    }
    setError("");
  }

  async function handleSave(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    const date = entryDateRef.current;
    const text = bodyRef.current;
    const day = today();
    if (date > day) {
      setError("Journals cannot be written for a future date.");
      return;
    }
    if (wordCount(text) > MAX_WORDS) {
      setError("A journal can have up to 1,000 words.");
      return;
    }
    setBusy(true);
    try {
      const saved = await saveJournal(token, date, text, day);
      storeEntry(saved, date);
      delete draftsRef.current[date];
      if (entryDateRef.current === date) {
        bodyRef.current = saved?.body ?? "";
        setBody(bodyRef.current);
      }
      setNotice(saved ? "Journal saved." : "Journal deleted.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save journal");
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete() {
    if (!window.confirm(`Delete the journal for ${entryDateRef.current}?`)) {
      return;
    }
    const date = entryDateRef.current;
    setError("");
    setNotice("");
    setBusy(true);
    try {
      await deleteJournal(token, date);
      storeEntry(null, date);
      delete draftsRef.current[date];
      bodyRef.current = "";
      setBody("");
      setNotice("Journal deleted.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete journal");
    } finally {
      setBusy(false);
    }
  }

  function lock() {
    setToken("");
    remember([]);
    bodyRef.current = "";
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
      draftsRef.current = {};
      lock();
      setConfigured(false);
      setNotice("Journals were erased.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not reset journals");
    }
  }

  function chooseDate(value: string) {
    const day = today();
    setLocalToday(day);
    if (!value) {
      return;
    }
    if (value > day) {
      setError("Journals cannot be written for a future date.");
      return;
    }
    showDate(value);
    setError("");
    setNotice("");
  }

  const pastMidnight = localToday > openedOn;
  const futureEntry = entryDate > localToday;

  return (
    <div id="journals" className="journals-section">
      <PageHeader
        title="Journals"
        description="Write a private daily entry."
      />
      {loading ? <StatusMessage kind="loading" message="Loading journals..." /> : null}
      {error ? <StatusMessage kind="error" className="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {!loading && !token ? (
        <form className="journals-form" onSubmit={handleUnlock}>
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
          <div className="journal-actions">
            <Button type="submit" disabled={busy}>
              {configured ? "Unlock journals" : "Set journal password"}
            </Button>
            {configured ? (
              <Button type="button" variant="secondary" onClick={() => void handleReset()}>
                Erase journals and set a new password
              </Button>
            ) : null}
          </div>
        </form>
      ) : null}
      {token ? (
        <div className="journals-open">
          {pastMidnight ? (
            <div className="journal-new-day">
              <p className="hint">
                This entry stays on {entryDate}. A new day has started.
              </p>
              <Button type="button" variant="secondary" onClick={openToday}>
                Go to today
              </Button>
            </div>
          ) : null}
          <form className="journals-form" onSubmit={handleSave}>
            <Field id="journal-date" label="Date">
              <input
                id="journal-date"
                type="date"
                value={entryDate}
                max={localToday}
                onChange={(event) => chooseDate(event.target.value)}
              />
            </Field>
            <Field id="journal-body" label={`Journal (${wordCount(body)} / 1,000 words)`}>
              <Dictation
                id="journal-body"
                value={body}
                readOnly={futureEntry}
                active={active}
                onChange={changeBody}
              />
            </Field>
            <div className="journal-actions">
              <Button type="submit" disabled={busy || futureEntry}>
                Save journal
              </Button>
              <Button type="button" variant="danger" disabled={busy} onClick={() => void handleDelete()}>
                Delete entry
              </Button>
              <Button type="button" variant="secondary" onClick={lock}>
                Lock journals
              </Button>
            </div>
          </form>
          {journals.length === 0 ? (
            <StatusMessage kind="empty" message="No journals yet." />
          ) : (
            <ul className="journal-list" aria-label="Past dates">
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
    </div>
  );
}
