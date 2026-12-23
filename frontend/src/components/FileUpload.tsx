import { FormEvent, useEffect, useState } from "react";
import { TerminationFile, deleteFile, listFiles, uploadFile } from "../api";

export default function FileUpload() {
  const [files, setFiles] = useState<TerminationFile[]>([]);
  const [selected, setSelected] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  async function refresh() {
    setFiles(await listFiles());
  }

  useEffect(() => {
    refresh().catch((err) => {
      setError(err instanceof Error ? err.message : "Could not load files");
    });
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setNotice("");
    if (!selected) {
      setError("Choose a file to upload");
      return;
    }
    try {
      await uploadFile(selected);
      setSelected(null);
      setNotice("File uploaded.");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "That file could not be added");
    }
  }

  async function handleDelete(id: string) {
    setError("");
    setNotice("");
    try {
      await deleteFile(id);
      setNotice("File deleted.");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete file");
    }
  }

  return (
    <section>
      <h2>Termination files</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="termination-file">Upload a signed or received file</label>
        <input
          id="termination-file"
          type="file"
          onChange={(event) => setSelected(event.target.files?.[0] ?? null)}
        />
        <button type="submit">Upload file</button>
      </form>
      {files.length === 0 ? <p className="hint">No files uploaded yet.</p> : null}
      <ul>
        {files.map((file) => (
          <li key={file.id}>
            <div className="row">
              <a href={`/api/files/${file.id}`} target="_blank" rel="noreferrer">
                {file.original_name}
              </a>
              <button
                type="button"
                className="secondary"
                onClick={() => handleDelete(file.id)}
              >
                Delete
              </button>
            </div>
          </li>
        ))}
      </ul>
      {notice ? <p>{notice}</p> : null}
      {error ? <p className="error">{error}</p> : null}
    </section>
  );
}
