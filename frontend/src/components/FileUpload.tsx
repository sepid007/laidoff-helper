import { FormEvent, useEffect, useState } from "react";
import { TerminationFile, deleteFile, listFiles, uploadFile } from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import PageHeader from "./shared/PageHeader";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";

function uploadedOn(value: string) {
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleDateString("en-CA");
}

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
    <div id="files" className="files-section">
      <PageHeader
        title="Termination files"
        description="Upload a signed or received file"
      />
      <form className="files-form" onSubmit={handleSubmit}>
        <Field id="termination-file" label="File">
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
      {files.length > 0 ? (
        <Table className="files-table" wrapClassName="files-table-wrap">
          <thead>
            <tr>
              <th>File</th>
              <th>Uploaded</th>
              <th>
                <span className="visually-hidden">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {files.map((file) => (
              <tr key={file.id}>
                <td data-label="File">
                  <a href={`/api/files/${file.id}`} target="_blank" rel="noreferrer">
                    {file.original_name}
                  </a>
                </td>
                <td data-label="Uploaded">{uploadedOn(file.uploaded_at)}</td>
                <td className="files-row-actions" data-label="Actions">
                  <Button
                    type="button"
                    variant="secondary"
                    disabled={Boolean(busy)}
                    onClick={() => handleDelete(file.id)}
                  >
                    Delete
                    <span className="visually-hidden"> {file.original_name}</span>
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </Table>
      ) : null}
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
    </div>
  );
}
