import { FormEvent, useEffect, useState } from "react";
import { TerminationFile, deleteFile, listFiles, uploadFile } from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import Panel from "./shared/Panel";
import StatusMessage from "./shared/StatusMessage";

export default function FileUpload() {
  const [files, setFiles] = useState<TerminationFile[]>([]);
  const [selected, setSelected] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [loadFailed, setLoadFailed] = useState(false);
  const [busy, setBusy] = useState("");

  async function refresh() {
    setFiles(await listFiles());
  }

  async function load() {
    setLoading(true);
    setLoadFailed(false);
    setError("");
    try {
      await refresh();
    } catch (err) {
      setLoadFailed(true);
      setError(err instanceof Error ? err.message : "Could not load files");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    setLoadFailed(false);
    if (!selected) {
      setError("Choose a file to upload");
      return;
    }
    setBusy("Uploading file...");
    try {
      await uploadFile(selected);
      setSelected(null);
      setNotice("File uploaded.");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "That file could not be added");
    } finally {
      setBusy("");
    }
  }

  async function handleDelete(id: string) {
    setError("");
    setNotice("");
    setLoadFailed(false);
    setBusy("Deleting file...");
    try {
      await deleteFile(id);
      setNotice("File deleted.");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete file");
    } finally {
      setBusy("");
    }
  }

  return (
    <Panel id="files" title="Termination files" className="files-panel files-compact">
      <form className="files-form" onSubmit={handleSubmit}>
        <Field id="termination-file" label="Upload a signed or received file">
          <input
            id="termination-file"
            type="file"
            onChange={(event) => setSelected(event.target.files?.[0] ?? null)}
          />
        </Field>
        <Button type="submit" disabled={Boolean(busy)}>
          Upload file
        </Button>
      </form>
      {loading ? <StatusMessage kind="loading" message="Loading files..." /> : null}
      {busy ? <StatusMessage kind="loading" message={busy} /> : null}
      {!loading && !loadFailed && files.length === 0 ? (
        <StatusMessage kind="empty" message="No files uploaded yet." />
      ) : null}
      <ul className="file-list">
        {files.map((file) => (
          <li key={file.id}>
            <div className="row">
              <a href={`/api/files/${file.id}`} target="_blank" rel="noreferrer">
                {file.original_name}
              </a>
              <Button
                type="button"
                variant="secondary"
                disabled={Boolean(busy)}
                onClick={() => handleDelete(file.id)}
              >
                Delete
              </Button>
            </div>
          </li>
        ))}
      </ul>
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {error ? (
        <StatusMessage
          kind="error"
          className="error"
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
    </Panel>
  );
}
