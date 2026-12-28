import { useEffect, useRef, useState } from "react";
import {
  ResumeDeletePreview,
  ResumeVersion,
  deleteResume,
  listResumes,
  makeMainResume,
  resumeDeletePreview,
  resumeDownloadUrl,
  uploadResume,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import StatusMessage from "./shared/StatusMessage";
import Table from "./shared/Table";

const ACCEPT = ".pdf,.docx,.odt,.rtf,.txt";

function uploadedOn(value: string) {
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleDateString("en-CA");
}

export default function JobsResumes() {
  const [resumes, setResumes] = useState<ResumeVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [pending, setPending] = useState<{ version: ResumeVersion; preview: ResumeDeletePreview } | null>(null);
  const input = useRef<HTMLInputElement>(null);

  async function load() {
    setError("");
    try {
      setResumes(await listResumes());
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load resumes");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function handleUpload() {
    setError("");
    setNotice("");
    if (!file) {
      setError("Choose a resume file first");
      return;
    }
    setUploading(true);
    try {
      await uploadResume(file);
      setNotice("Resume uploaded.");
      setFile(null);
      if (input.current) {
        input.current.value = "";
      }
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not upload resume");
    } finally {
      setUploading(false);
    }
  }

  async function handleMain(version: ResumeVersion) {
    setError("");
    setNotice("");
    try {
      await makeMainResume(version.id);
      setNotice("Main resume updated.");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not update the main resume");
    }
  }

  async function handleDelete(version: ResumeVersion) {
    setError("");
    setNotice("");
    try {
      const preview = await resumeDeletePreview(version.id);
      setPending({ version, preview });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not check where this resume text is stored");
    }
  }

  async function confirmDelete(copies: "delete" | "keep") {
    if (!pending) {
      return;
    }
    setError("");
    setNotice("");
    try {
      await deleteResume(pending.version.id, copies);
      setPending(null);
      setNotice("Resume deleted.");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete resume");
    }
  }

  return (
    <div className="jobs-tab jobs-resumes">
      {loading ? <StatusMessage kind="loading" message="Loading resumes..." /> : null}
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}

      {pending ? (
        <div className="jobs-delete-preview">
          <p>Delete {pending.version.original_name}? EDD fields stay either way.</p>
          {pending.preview.pasted_text.length > 0 ? (
            <p>
              Pasted text:{" "}
              {pending.preview.pasted_text.map((item) => `${item.company}, ${item.position}`).join("; ")}
            </p>
          ) : null}
          {pending.preview.drafts.length > 0 ? (
            <p>
              Drafts: {pending.preview.drafts.map((item) => `${item.company}, ${item.position}`).join("; ")}
            </p>
          ) : null}
          {pending.preview.applied_copies.length > 0 ? (
            <p>
              Applied copies:{" "}
              {pending.preview.applied_copies.map((item) => `${item.company}, ${item.position}`).join("; ")}
            </p>
          ) : null}
          <div className="jobs-actions">
            <Button type="button" variant="danger" onClick={() => void confirmDelete("delete")}>
              Delete all of it
            </Button>
            {pending.preview.applied_copies.length > 0 ? (
              <Button type="button" variant="secondary" onClick={() => void confirmDelete("keep")}>
                Keep the Applied copies
              </Button>
            ) : null}
            <Button type="button" variant="secondary" onClick={() => setPending(null)}>
              Cancel
            </Button>
          </div>
        </div>
      ) : null}

      <div className="jobs-upload">
        <Field id="resume-file" label="Resume file">
          <input
            id="resume-file"
            ref={input}
            type="file"
            accept={ACCEPT}
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
        </Field>
        <p className="hint">PDF, Word (.docx), OpenDocument, RTF, or text, up to 10 MB.</p>
        <div className="jobs-actions">
          <Button type="button" disabled={uploading} onClick={() => void handleUpload()}>
            Upload resume
          </Button>
        </div>
      </div>

      {!loading && !error && resumes.length === 0 ? (
        <StatusMessage kind="empty" message="No resume versions yet." />
      ) : null}

      {resumes.length > 0 ? (
        <Table className="jobs-table" wrapClassName="jobs-table-wrap">
            <thead>
              <tr>
                <th>File</th>
                <th>Uploaded</th>
                <th>Main</th>
                <th>Used by</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {resumes.map((version) => (
                <tr key={version.id}>
                  <td data-label="File">{version.original_name}</td>
                  <td data-label="Uploaded">{uploadedOn(version.uploaded_at)}</td>
                  <td data-label="Main">{version.is_main ? <span className="jobs-main-marker">Main</span> : ""}</td>
                  <td data-label="Used by">
                    {version.used_by === 1 ? "1 application" : `${version.used_by} applications`}
                  </td>
                  <td className="jobs-row-actions" data-label="Actions">
                    <a className="button secondary" href={resumeDownloadUrl(version.id)}>
                      Download<span className="visually-hidden"> {version.original_name}</span>
                    </a>
                    {!version.is_main ? (
                      <Button type="button" variant="secondary" onClick={() => void handleMain(version)}>
                        Make main<span className="visually-hidden"> {version.original_name}</span>
                      </Button>
                    ) : null}
                    <Button type="button" variant="danger" onClick={() => void handleDelete(version)}>
                      Delete<span className="visually-hidden"> {version.original_name}</span>
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
        </Table>
      ) : null}
    </div>
  );
}
