import { ReactNode, useEffect, useState } from "react";
import {
  AgentItem,
  AgentQuestion,
  AgentRequestError,
  AgentRun,
  AgentStatus,
  AgentStep,
  AgentSuggestion,
  AgentSummary,
  JobApplicationDetail,
  ResumeVersion,
  actOnAgentItem,
  actOnAgentQuestion,
  actOnAgentSuggestion,
  cancelAgentRun,
  coverLetterUrl,
  getAgentRun,
  getAgentSummary,
  saveSearchProvider,
  startDraft,
  startInterviewPrep,
  startResearch,
  retryResearchSection,
} from "../api";
import Button from "./shared/Button";
import Field from "./shared/Field";
import StatusMessage from "./shared/StatusMessage";

export const NOT_SET_UP = "The job agent is not set up. Add OPENAI_API_KEY to .env and restart Dorood. You can still add and edit applications by hand.";
const RESEARCH_UNAVAILABLE = "Web research is unavailable. Add TAVILY_API_KEY to .env and restart Dorood.";
const POLL_MS = 2000;

const ACTION_LABELS: Record<string, string> = {
  search_web: "Searched the web",
  open_page: "Opened a page",
  search_my_people: "Looked through People",
  read_job_posting: "Read the job posting",
  read_resume: "Read your resume",
  record_finding: "Recorded a finding",
  ask_user: "Asked you a question",
  finish: "Finished",
};

const SECTION_LABELS: Record<string, string> = {
  fields: "Application fields",
  people_known: "People you know",
  referral: "Referral requests",
  comparison: "Resume comparison",
  cover_letter: "Cover letter",
  what_it_does: "What it does",
  recent_news: "Recent news",
  size: "Size",
  layoffs: "Layoffs",
  interview_reports: "Interview reports",
  recruiter: "Recruiter",
  practice_questions: "Practice questions",
};

const RESEARCH_TOPICS = ["what_it_does", "recent_news", "size", "layoffs"];
const CLOSED_RESEARCH_KINDS = new Set(["research", "interview_reports", "recruiter", "people_known"]);

function isClosedResearchKind(kind: string) {
  return CLOSED_RESEARCH_KINDS.has(kind);
}

function currentResearchItem(items: AgentItem[]) {
  return items.find((item) => item.state !== "discarded") ?? items[0];
}

const RUN_KIND_LABELS: Record<AgentRun["kind"], string> = {
  prepare: "Prepare",
  research: "Research and drafts",
  draft: "Drafts",
  interview_prep: "Practice questions",
};

const STATE_LABELS: Record<AgentRun["state"], string> = {
  running: "Running",
  finished: "Finished",
  search_limit: "Stopped at the search limit",
  time_limit: "Stopped at the time limit",
  cancelled: "Cancelled",
  failed: "Failed",
};

const BASED_ON_LABELS = {
  job: "job description",
  resume: "resume",
  interview_report: "interview report",
} as const;

const EDITABLE = new Set<AgentItem["kind"]>(["cover_letter", "referral_request", "practice_questions"]);

type InterviewFields = { date: string; time: string; interviewer: string; location_or_link: string };

const BLANK_INTERVIEW: InterviewFields = { date: "", time: "", interviewer: "", location_or_link: "" };

function message(err: unknown, fallback: string) {
  return err instanceof Error ? err.message : fallback;
}

function formatTime(value: string) {
  return new Date(value).toLocaleTimeString([], { hour: "numeric", minute: "2-digit", second: "2-digit" });
}

function formatStart(value: string) {
  return new Date(value).toLocaleString([], {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

function searchesUsed(run: AgentRun) {
  return `${run.searches_used} of ${run.max_searches} searches used`;
}

function stepPrefix(step: AgentStep) {
  switch (step.kind) {
    case "search":
      return `Searched: ${step.detail}`;
    case "search_blocked":
      return `Blocked search: ${step.detail}`;
    case "page_read":
      return "Read page: ";
    case "page_skipped":
      return step.link ? "Skipped page: " : `Skipped page: ${step.detail}`;
    case "search_result_used":
      return "Used search result: ";
    case "draft_made":
      return `Made draft: ${step.detail}`;
    case "check_failed":
      return `Check failed: ${step.detail}`;
    case "error":
      return `Problem: ${step.detail}`;
    default:
      return step.detail;
  }
}

export function stepText(step: AgentStep) {
  const prefix = stepPrefix(step);
  if (!step.link || !prefix.endsWith(": ")) {
    return prefix;
  }
  const suffix = step.kind === "page_skipped" ? ` (${step.detail})` : "";
  return `${prefix}${step.link}${suffix}`;
}

function StepLine({ step }: { step: AgentStep }) {
  if (step.action) {
    const input = step.input ?? "";
    const linked = /^https?:\/\//.test(input);
    return (
      <li>
        <time dateTime={step.at}>{formatTime(step.at)}</time> {ACTION_LABELS[step.action] ?? step.action}{" "}
        {linked ? (
          <a href={input} target="_blank" rel="noopener noreferrer">
            {input}
          </a>
        ) : (
          input
        )}
        <span> Reason: {step.reason || "No reason given"}</span>
        <span> {step.detail}</span>
        {step.outcome === "refused" ? <span> Refused</span> : null}
        {step.outcome === "rejected" ? <span> Rejected</span> : null}
      </li>
    );
  }
  const prefix = stepPrefix(step);
  const linked = step.link && prefix.endsWith(": ");
  return (
    <li>
      <time dateTime={step.at}>{formatTime(step.at)}</time>{" "}
      {linked ? (
        <>
          {prefix}
          <a href={step.link!} target="_blank" rel="noopener noreferrer">
            {step.link}
          </a>
          {step.kind === "page_skipped" ? ` (${step.detail})` : null}
        </>
      ) : (
        prefix
      )}
    </li>
  );
}

export function RunSteps({ run }: { run: AgentRun }) {
  return (
    <div className="agent-steps">
      <p>{searchesUsed(run)}</p>
      {run.steps.length === 0 ? (
        <p className="hint">No steps were logged.</p>
      ) : (
        <ol>
          {run.steps.map((step) => (
            <StepLine key={step.id} step={step} />
          ))}
        </ol>
      )}
    </div>
  );
}

function incompleteText(run: AgentRun) {
  return run.incomplete.map((section) => SECTION_LABELS[section] ?? section).join(", ");
}

function stoppedMessage(run: AgentRun | undefined): { kind: "notice" | "error"; text: string } | null {
  if (!run || run.kind === "prepare" || run.state === "running" || run.state === "finished") {
    return null;
  }
  const notFinished = run.incomplete.length ? ` Not finished: ${incompleteText(run)}.` : "";
  if (run.state === "search_limit") {
    return { kind: "notice", text: `The last run stopped at the ${run.max_searches}-search limit.${notFinished}` };
  }
  if (run.state === "time_limit") {
    return { kind: "notice", text: `The last run stopped at the 10-minute limit.${notFinished}` };
  }
  if (run.state === "cancelled") {
    return { kind: "notice", text: `You cancelled the last run.${notFinished}` };
  }
  return { kind: "error", text: `The last run failed: ${run.error ?? "Something went wrong."}` };
}

function waitingCount(items: AgentItem[]) {
  return items.filter((item) => item.state === "waiting" && item.kind !== "practice_questions").length;
}

function SourceLink({ url, title }: { url: string; title?: string }) {
  return (
    <a href={url} target="_blank" rel="noopener noreferrer">
      {title || url}
    </a>
  );
}

type Props = {
  application: JobApplicationDetail;
  resumes: ResumeVersion[];
  status: AgentStatus;
  onOpenResumes?: () => void;
  afterResearch?: ReactNode;
};

export default function JobsAgent({ application, resumes, status, onOpenResumes, afterResearch }: Props) {
  const mainResume = resumes.find((version) => version.is_main);
  const [summary, setSummary] = useState<AgentSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [running, setRunning] = useState<AgentRun | null>(null);
  const [resumeId, setResumeId] = useState(application.resume_id ?? mainResume?.id ?? "");
  const [needs, setNeeds] = useState<string | null>(null);
  const [resumeText, setResumeText] = useState("");
  const [confirmRerun, setConfirmRerun] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editText, setEditText] = useState("");
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [followUpDates, setFollowUpDates] = useState<Record<string, string>>({});
  const [interviewFields, setInterviewFields] = useState<Record<string, InterviewFields>>({});
  const [showLog, setShowLog] = useState(false);
  const [openRun, setOpenRun] = useState<AgentRun | null>(null);
  const [answerDrafts, setAnswerDrafts] = useState<Record<string, string>>({});
  const [editingAnswer, setEditingAnswer] = useState<string | null>(null);
  const [questionErrors, setQuestionErrors] = useState<Record<string, string>>({});
  const [instructionLines, setInstructionLines] = useState<string[]>([]);
  const [safetyAction, setSafetyAction] = useState<"research" | "interview" | null>(null);
  const [usedCopy, setUsedCopy] = useState(false);
  const [searchProvider, setSearchProvider] = useState(status.search_provider ?? "tavily");
  const [searchReady, setSearchReady] = useState(status.search);
  const providerChoices = status.search_providers?.length ? status.search_providers : ["tavily"];

  async function load(showLoading = true) {
    if (showLoading) {
      setLoading(true);
    }
    try {
      const next = await getAgentSummary(application.id);
      setSummary(next);
      setRunning(next.running);
      if (next.instruction_lines && next.instruction_lines.length > 0) {
        setInstructionLines(next.instruction_lines);
        setSafetyAction("interview");
      }
    } catch (err) {
      setError(message(err, "Could not load the job agent"));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [application.id]);

  const runningId = running?.state === "running" ? running.id : null;

  useEffect(() => {
    if (!runningId) {
      return undefined;
    }
    let stopped = false;
    const timer = window.setInterval(() => {
      void (async () => {
        try {
          const run = await getAgentRun(runningId);
          if (stopped) {
            return;
          }
          if (run.state === "running") {
            if (run.kind === "research") {
              await load(false);
            }
            setRunning(run);
          } else {
            setRunning(null);
            await load(false);
          }
        } catch (err) {
          if (!stopped) {
            setError(message(err, "Could not check the run"));
          }
        }
      })();
    }, POLL_MS);
    return () => {
      stopped = true;
      window.clearInterval(timer);
    };
  }, [runningId]);

  function setItems(update: (items: AgentItem[]) => AgentItem[]) {
    setSummary((current) => {
      if (!current) {
        return current;
      }
      const items = update(current.items);
      return { ...current, items, waiting_count: waitingCount(items) };
    });
  }

  async function handleSearchProvider(next: string) {
    setError("");
    try {
      const saved = await saveSearchProvider(next);
      setSearchProvider(saved.search_provider);
      setSearchReady(saved.search);
    } catch (err) {
      setError(message(err, "Could not save the search provider"));
    }
  }

  async function handleResearch(confirmed = false, safetyConfirmed = false) {
    setError("");
    setNotice("");
    if (!confirmed && !safetyConfirmed && summary && summary.waiting_count > 0) {
      setConfirmRerun(true);
      return;
    }
    setConfirmRerun(false);
    try {
      const run = await startResearch(application.id, {
        resume_id: resumeId || null,
        resume_text: needs === "resume_text" ? resumeText : null,
        ...(safetyConfirmed ? { safety_confirmed: true } : {}),
      });
      setNeeds(null);
      setResumeText("");
      setInstructionLines([]);
      setSafetyAction(null);
      setRunning(run);
      await load(false);
    } catch (err) {
      if (err instanceof AgentRequestError && err.instructionLines.length > 0) {
        setInstructionLines(err.instructionLines);
        setSafetyAction("research");
        return;
      }
      if (err instanceof AgentRequestError && err.needs) {
        setNeeds(err.needs);
      }
      setError(message(err, "Could not start Research and drafts"));
    }
  }

  async function handleDraft() {
    setError("");
    setNotice("");
    try {
      const run = await startDraft(application.id);
      setRunning(run);
      await load(false);
    } catch (err) {
      setError(message(err, "Could not start drafting"));
    }
  }

  async function handleNewQuestions(safetyConfirmed = false) {
    setError("");
    setNotice("");
    try {
      setRunning(await startInterviewPrep(application.id, { safety_confirmed: safetyConfirmed }));
      setUsedCopy(Boolean(summary?.applied_copy?.available));
      setInstructionLines([]);
      setSafetyAction(null);
      await load(false);
    } catch (err) {
      if (err instanceof AgentRequestError && err.instructionLines.length > 0) {
        setInstructionLines(err.instructionLines);
        setSafetyAction("interview");
        return;
      }
      setError(message(err, "Could not get new questions"));
    }
  }

  async function handleRetry(section: string) {
    setError("");
    setNotice("");
    try {
      const run = await retryResearchSection(application.id, section);
      setRunning(run);
      await load(false);
    } catch (err) {
      setError(message(err, "Could not retry that section"));
    }
  }

  async function handleCancel() {
    if (!running) {
      return;
    }
    setError("");
    try {
      setRunning(await cancelAgentRun(running.id));
      setNotice("Cancelling. The run stops before its next step.");
    } catch (err) {
      setError(message(err, "Could not cancel the run"));
    }
  }

  async function handleItem(item: AgentItem, action: "approve" | "discard") {
    setError("");
    setNotice("");
    try {
      const saved = await actOnAgentItem(item.id, action);
      if (item.kind.startsWith("fit_")) {
        await load(false);
        return;
      }
      setItems((items) =>
        action === "discard"
          ? isClosedResearchKind(item.kind)
            ? items.map((entry) => (entry.id === item.id ? saved : entry))
            : items.filter((entry) => entry.id !== item.id)
          : items.map((entry) => (entry.id === item.id ? saved : entry)),
      );
    } catch (err) {
      setError(message(err, "Could not update that item"));
    }
  }

  function startEdit(item: AgentItem) {
    setEditingId(item.id);
    setEditText(item.text ?? "");
  }

  async function saveEdit(item: AgentItem) {
    setError("");
    setNotice("");
    if (!editText.trim()) {
      setError("The text cannot be empty.");
      return;
    }
    try {
      const saved = await actOnAgentItem(item.id, "edit", editText);
      setItems((items) => items.map((entry) => (entry.id === item.id ? saved : entry)));
      setEditingId(null);
      setNotice("Edit saved. It still waits for your approval.");
    } catch (err) {
      setError(message(err, "Could not save the edit"));
    }
  }

  async function copy(item: AgentItem) {
    setError("");
    try {
      await navigator.clipboard.writeText(item.text ?? "");
      setCopiedId(item.id);
    } catch {
      setError("Could not copy. Select the text and copy it instead.");
    }
  }

  function interviewValue(id: string) {
    return interviewFields[id] ?? BLANK_INTERVIEW;
  }

  function setInterviewValue(id: string, key: keyof InterviewFields, value: string) {
    setInterviewFields((current) => ({ ...current, [id]: { ...(current[id] ?? BLANK_INTERVIEW), [key]: value } }));
  }

  async function handleSuggestion(suggestion: AgentSuggestion, action: "approve" | "dismiss") {
    setError("");
    setNotice("");
    let body: Parameters<typeof actOnAgentSuggestion>[1] = { action };
    if (action === "approve" && suggestion.kind === "follow_up") {
      const date = followUpDates[suggestion.id] ?? suggestion.proposed_on ?? "";
      if (!date) {
        setError("Choose a follow-up date.");
        return;
      }
      body = { action, date };
    }
    if (action === "approve" && suggestion.kind === "interview_event") {
      const fields = interviewValue(suggestion.id);
      if (!fields.date || !fields.time || !fields.interviewer.trim() || !fields.location_or_link.trim()) {
        setError("Fill in the date, time, interviewer, and location or link.");
        return;
      }
      body = { action, ...fields };
    }
    try {
      const result = await actOnAgentSuggestion(suggestion.id, body);
      setSummary((current) =>
        current ? { ...current, suggestions: current.suggestions.filter((entry) => entry.id !== suggestion.id) } : current,
      );
      setNotice(result.event ? `Added to Calendar: ${result.event.title}.` : "Suggestion dismissed.");
    } catch (err) {
      setError(message(err, "Could not update that suggestion"));
    }
  }

  async function handleQuestion(question: AgentQuestion, action: "answer" | "skip") {
    setQuestionErrors((current) => ({ ...current, [question.id]: "" }));
    try {
      const saved = await actOnAgentQuestion(question.id, action, answerDrafts[question.id] ?? question.answer ?? "");
      setSummary((current) => {
        if (!current) {
          return current;
        }
        const questions = (current.questions ?? [])
          .map((entry) => (entry.id === saved.id ? saved : entry))
          .filter((entry) => entry.state !== "skipped");
        return { ...current, questions };
      });
      setEditingAnswer(null);
    } catch (err) {
      setQuestionErrors((current) => ({ ...current, [question.id]: message(err, "Could not update that question") }));
    }
  }

  async function openRunSteps(run: AgentRun) {
    setError("");
    if (openRun?.id === run.id) {
      setOpenRun(null);
      return;
    }
    try {
      setOpenRun(await getAgentRun(run.id));
    } catch (err) {
      setError(message(err, "Could not load that run"));
    }
  }

  const items = summary?.items ?? [];
  const ofKind = (kind: AgentItem["kind"]) => items.filter((item) => item.kind === kind);
  const runs = summary?.runs ?? [];
  const lastRun = runs.find((run) => run.kind !== "prepare");
  const stopped = running ? null : stoppedMessage(lastRun);
  const researchRunning = running?.state === "running";
  const researchSectionRunning = running?.kind === "research" && running.state === "running";

  function reusedLine(item: AgentItem) {
    const company = item.payload.reused_from_company;
    const position = item.payload.reused_from_position;
    const finished = item.payload.reused_finished_on;
    if (!company || !position || !finished) {
      return null;
    }
    return (
      <p className="hint agent-reused">
        Reused from {company}, {position}. Researched {finished}.
      </p>
    );
  }

  function stateLabel(item: AgentItem) {
    if (item.state === "check_failed") {
      return <p className="agent-state agent-state-failed">{item.check_message}</p>;
    }
    return (
      <p className={`agent-state agent-state-${item.state}`}>
        {item.state === "approved" ? "Approved" : item.state === "discarded" ? "Discarded" : "Waiting for approval"}
        {item.edited ? " · Edited" : ""}
      </p>
    );
  }

  function itemActions(item: AgentItem, name: string, extra: { copy?: boolean; downloads?: boolean } = {}) {
    if (item.state === "check_failed") {
      const canEditFailed = item.kind === "cover_letter" || item.kind === "referral_request";
      return (
        <div className="jobs-actions">
          {canEditFailed ? (
            <Button type="button" variant="secondary" onClick={() => startEdit(item)}>
              Edit
              <span className="visually-hidden"> {name}</span>
            </Button>
          ) : null}
          <Button type="button" variant="danger" onClick={() => void handleItem(item, "discard")}>
            Discard
            <span className="visually-hidden"> {name}</span>
          </Button>
        </div>
      );
    }
    if (item.state === "discarded") {
      return null;
    }
    if (item.state === "approved") {
      if (!extra.copy && !extra.downloads) {
        return null;
      }
      return (
        <div className="jobs-actions">
          {extra.copy ? (
            <Button type="button" variant="secondary" onClick={() => void copy(item)}>
              {copiedId === item.id ? "Copied" : "Copy"}
              <span className="visually-hidden"> {name}</span>
            </Button>
          ) : null}
          {extra.downloads ? (
            <>
              <a className="button secondary" href={coverLetterUrl(item.id, "docx")} download>
                Download Word
              </a>
              <a className="button secondary" href={coverLetterUrl(item.id, "pdf")} download>
                Download PDF
              </a>
            </>
          ) : null}
        </div>
      );
    }
    return (
      <div className="jobs-actions">
        <Button type="button" onClick={() => void handleItem(item, "approve")}>
          Approve
          <span className="visually-hidden"> {name}</span>
        </Button>
        {EDITABLE.has(item.kind) ? (
          <Button type="button" variant="secondary" onClick={() => startEdit(item)}>
            Edit
            <span className="visually-hidden"> {name}</span>
          </Button>
        ) : null}
        <Button type="button" variant="danger" onClick={() => void handleItem(item, "discard")}>
          Discard
          <span className="visually-hidden"> {name}</span>
        </Button>
      </div>
    );
  }

  function draftBody(item: AgentItem, name: string) {
    if (editingId === item.id) {
      return (
        <div className="agent-editor">
          <Field id={`agent-edit-${item.id}`} label={`Edit ${name}`}>
            <textarea
              id={`agent-edit-${item.id}`}
              rows={12}
              value={editText}
              onChange={(event) => setEditText(event.target.value)}
            />
          </Field>
          <div className="jobs-actions">
            <Button type="button" onClick={() => void saveEdit(item)}>
              Save
            </Button>
            <Button type="button" variant="secondary" onClick={() => setEditingId(null)}>
              Cancel
            </Button>
          </div>
        </div>
      );
    }
    const showCompare =
      item.payload.review?.status === "finished" && (item.payload.review.changes?.length ?? 0) > 0;
    return (
      <>
        {reviewBlock(item)}
        {item.text && !showCompare ? <div className="agent-draft">{item.text}</div> : null}
      </>
    );
  }

  function reviewBlock(item: AgentItem) {
    const review = item.payload.review;
    if (!review) {
      return null;
    }
    const showCompare = review.status === "finished" && (review.changes?.length ?? 0) > 0;
    const warnings = review.new_fact_warnings ?? [];
    return (
      <div className="agent-review">
        {review.status && review.message ? <StatusMessage kind="notice" message={review.message} /> : null}
        {showCompare ? (
          <>
            <h6>Before</h6>
            <div className="agent-draft">{review.first_draft}</div>
            <h6>After</h6>
            <div className="agent-draft">{item.text}</div>
            <ul className="agent-list">
              {(review.changes ?? []).map((change, index) => (
                <li key={index}>{change.reason}</li>
              ))}
            </ul>
          </>
        ) : null}
        {(review.rejected_edits ?? []).length > 0 ? (
          <ul className="agent-list">
            {(review.rejected_edits ?? []).map((edit, index) => (
              <li key={index}>
                {edit.fact
                  ? `A reviewer edit was not used because it adds ${edit.fact}.`
                  : edit.note || "A reviewer edit was not used."}
              </li>
            ))}
          </ul>
        ) : null}
        {(review.copied_stretches ?? []).length > 0 ? (
          <div>
            <p>Still copied from the posting:</p>
            <ul className="agent-list">
              {(review.copied_stretches ?? []).map((stretch) => (
                <li key={stretch}>{stretch}</li>
              ))}
            </ul>
          </div>
        ) : null}
        {warnings.length > 0 ? (
          <StatusMessage kind="restriction" message={`This edit adds ${warnings.join(", ")}. You can keep it.`} />
        ) : null}
      </div>
    );
  }

  function referralCard(item: AgentItem) {
    const name = `referral request to ${item.person_name ?? "this person"}`;
    return (
      <article className="agent-card" key={item.id}>
        <p>
          <strong>To: {item.person_name}</strong>
        </p>
        {stateLabel(item)}
        {draftBody(item, name)}
        {editingId === item.id ? null : itemActions(item, name, { copy: true })}
      </article>
    );
  }

  function comparisonCard(item: AgentItem) {
    const { matches = [], gaps = [], wording = [] } = item.payload;
    return (
      <article className="agent-card" key={item.id}>
        {stateLabel(item)}
        {item.resume_name ? <p className="hint">Resume version: {item.resume_name}</p> : null}
        <h6>Strong matches</h6>
        {matches.length === 0 ? (
          <p>None found.</p>
        ) : (
          <ul className="agent-list">
            {matches.map((match, index) => (
              <li key={index}>
                {match.requirement}
                <blockquote className="agent-quote">{match.resume_quote}</blockquote>
              </li>
            ))}
          </ul>
        )}
        <h6>Gaps</h6>
        {gaps.length === 0 ? (
          <p>None found.</p>
        ) : (
          <ul className="agent-list">
            {gaps.map((gap, index) => (
              <li key={index}>{gap.requirement}</li>
            ))}
          </ul>
        )}
        <h6>Suggested wording</h6>
        {wording.length === 0 ? (
          <p>None found.</p>
        ) : (
          <ul className="agent-list">
            {wording.map((entry, index) => (
              <li key={index}>
                {entry.suggestion}
                <blockquote className="agent-quote">{entry.resume_quote}</blockquote>
              </li>
            ))}
          </ul>
        )}
        {itemActions(item, "resume comparison")}
      </article>
    );
  }

  function coverLetterCard(item: AgentItem) {
    return (
      <article className="agent-card" key={item.id}>
        {stateLabel(item)}
        {draftBody(item, "cover letter")}
        {editingId === item.id ? null : itemActions(item, "cover letter", { copy: true, downloads: true })}
      </article>
    );
  }

  function sectionStatus(item: AgentItem | undefined, shown: number) {
    if (!item) {
      return researchSectionRunning ? "searching" : "nothing_found";
    }
    if (item.payload.state === "searching" || item.payload.state === "failed") {
      return item.payload.state;
    }
    if (shown > 0) {
      return "found";
    }
    if (item.payload.state === "nothing_found" || item.payload.not_found || shown === 0) {
      return "nothing_found";
    }
    return "found";
  }

  function sectionActions(item: AgentItem | undefined, section: string, name: string) {
    if (!item || item.payload.state === "searching" || item.state === "discarded") {
      return null;
    }
    if (item.payload.state === "failed") {
      return (
        <div className="jobs-actions">
          <Button type="button" disabled={Boolean(researchRunning)} onClick={() => void handleRetry(section)}>
            Retry
            <span className="visually-hidden"> {name}</span>
          </Button>
        </div>
      );
    }
    return itemActions(item, name);
  }

  function topicCard(topic: string) {
    const item = currentResearchItem(ofKind("research").filter((entry) => entry.payload.topic === topic));
    const facts = (item?.payload.facts ?? []).filter((fact) => fact.source_url && fact.date);
    const status = sectionStatus(item, facts.length);
    if (!item && !researchSectionRunning && !showResearchSections) {
      return null;
    }
    const label = SECTION_LABELS[topic];
    return (
      <article className="agent-card" key={item?.id ?? topic}>
        <h6>{label}</h6>
        {item && status !== "searching" && status !== "failed" ? stateLabel(item) : null}
        {item ? reusedLine(item) : null}
        {item?.payload.incomplete_reason ? <p>Incomplete: {item.payload.incomplete_reason}</p> : null}
        {status === "searching" ? <p>Searching</p> : null}
        {status === "nothing_found" ? <p>Nothing found</p> : null}
        {status === "failed" ? <p>Failed{item?.payload.error ? `: ${item.payload.error}` : ""}</p> : null}
        {status === "found" ? (
          <ul className="agent-list">
            {facts.map((fact, index) => (
              <li key={index}>
                <p>{fact.statement}</p>
                {fact.supporting_text ? (
                  <>
                    <p>Supporting text</p>
                    <blockquote className="agent-quote">{fact.supporting_text}</blockquote>
                  </>
                ) : null}
                <p className="hint">
                  <SourceLink url={fact.source_url} title={fact.source_title} /> ·{" "}
                  {fact.date_kind === "published" ? "Published" : "Date read"} {fact.date}
                </p>
              </li>
            ))}
          </ul>
        ) : null}
        {sectionActions(item, topic, label)}
      </article>
    );
  }

  function reportsCard(item: AgentItem | undefined) {
    const reports = (item?.payload.reports ?? []).filter((report) => report.source_url && report.date);
    const status = sectionStatus(item, reports.length);
    return (
      <article className="agent-card" key={item?.id ?? "interview_reports"}>
        {item && status !== "searching" && status !== "failed" ? stateLabel(item) : null}
        {status === "searching" ? <p>Searching</p> : null}
        {status === "nothing_found" ? <p>Nothing found</p> : null}
        {status === "failed" ? <p>Failed{item?.payload.error ? `: ${item.payload.error}` : ""}</p> : null}
        {status === "found" ? (
          <ul className="agent-list">
            {reports.map((report, index) => (
              <li key={index}>
                <p>
                  <span className="agent-tag">Personal report</span>
                  {report.role_match === "other_role" ? (
                    <span className="agent-tag">Other role at this company</span>
                  ) : null}
                </p>
                <p>{report.summary}</p>
                {report.supporting_text ? (
                  <>
                    <p>Supporting text</p>
                    <blockquote className="agent-quote">{report.supporting_text}</blockquote>
                  </>
                ) : null}
                <p className="hint">
                  <SourceLink url={report.source_url} title={report.source_title} /> ·{" "}
                  {report.date_kind === "published" ? "Published" : "Date read"} {report.date}
                </p>
              </li>
            ))}
          </ul>
        ) : null}
        {sectionActions(item, "interview_reports", "interview reports")}
      </article>
    );
  }

  function recruiterCard(item: AgentItem | undefined) {
    const leads = (item?.payload.leads ?? []).filter((lead) => lead.source_url && lead.date && lead.name && lead.title);
    const status = sectionStatus(item, leads.length);
    return (
      <article className="agent-card" key={item?.id ?? "recruiter"}>
        {item && status !== "searching" && status !== "failed" ? stateLabel(item) : null}
        {status === "searching" ? <p>Searching</p> : null}
        {status === "nothing_found" ? <p>Nothing found</p> : null}
        {status === "failed" ? <p>Failed{item?.payload.error ? `: ${item.payload.error}` : ""}</p> : null}
        {status === "found" ? (
          <>
            <p>Recruiter names</p>
            <ul className="agent-list agent-recruiter-names">
              {[...new Set(leads.map((lead) => lead.name))].map((name) => (
                <li key={name}>{name}</li>
              ))}
            </ul>
            <ul className="agent-list">
              {leads.map((lead, index) => (
                <li key={index}>
                  <p>
                    <strong>{lead.name}</strong> · {lead.title}
                  </p>
                  {lead.supporting_text ? (
                    <>
                      <p>Supporting text</p>
                      <blockquote className="agent-quote">{lead.supporting_text}</blockquote>
                    </>
                  ) : null}
                  <p className="hint">
                    <SourceLink url={lead.source_url} title={lead.source_title} /> ·{" "}
                    {lead.date_kind === "published" ? "Published" : "Date read"} {lead.date}
                    {lead.from_search_result ? " · From search results; page not opened" : null}
                  </p>
                </li>
              ))}
            </ul>
          </>
        ) : null}
        {sectionActions(item, "recruiter", "recruiter leads")}
      </article>
    );
  }

  function questionsCard(item: AgentItem) {
    const questions = item.payload.questions ?? [];
    return (
      <article className="agent-card" key={item.id}>
        {stateLabel(item)}
        {editingId === item.id || item.edited ? (
          draftBody(item, "practice questions")
        ) : (
          <ol className="agent-list">
            {questions.map((question, index) => (
              <li key={index}>
                <p>{question.question}</p>
                <p className="hint">Based on: {BASED_ON_LABELS[question.based_on]}</p>
                {question.hint ? (
                  <div className="hint">
                    Hint: {question.hint}
                    {question.resume_quote ? (
                      <blockquote className="agent-quote">{question.resume_quote}</blockquote>
                    ) : null}
                  </div>
                ) : null}
              </li>
            ))}
          </ol>
        )}
        {editingId === item.id ? null : itemActions(item, "practice questions")}
      </article>
    );
  }

  function suggestionCard(suggestion: AgentSuggestion) {
    if (suggestion.kind === "follow_up") {
      const date = followUpDates[suggestion.id] ?? suggestion.proposed_on ?? "";
      return (
        <article className="agent-card" key={suggestion.id}>
          <p>
            <strong>Follow up on {suggestion.proposed_on}?</strong>
          </p>
          {suggestion.note ? <p className="hint">{suggestion.note}</p> : null}
          <Field id={`agent-follow-up-${suggestion.id}`} label="Follow-up date">
            <input
              id={`agent-follow-up-${suggestion.id}`}
              type="date"
              value={date}
              onChange={(event) => setFollowUpDates((current) => ({ ...current, [suggestion.id]: event.target.value }))}
            />
          </Field>
          <div className="jobs-actions">
            <Button type="button" onClick={() => void handleSuggestion(suggestion, "approve")}>
              Add to Calendar
            </Button>
            <Button type="button" variant="secondary" onClick={() => void handleSuggestion(suggestion, "dismiss")}>
              Dismiss
            </Button>
          </div>
        </article>
      );
    }
    const fields = interviewValue(suggestion.id);
    const id = (key: string) => `agent-interview-${key}-${suggestion.id}`;
    return (
      <article className="agent-card" key={suggestion.id}>
        <p>
          <strong>Add the interview to Calendar?</strong>
        </p>
        <div className="agent-fields">
          <Field id={id("date")} label="Date">
            <input
              id={id("date")}
              type="date"
              required
              value={fields.date}
              onChange={(event) => setInterviewValue(suggestion.id, "date", event.target.value)}
            />
          </Field>
          <Field id={id("time")} label="Time">
            <input
              id={id("time")}
              type="time"
              required
              value={fields.time}
              onChange={(event) => setInterviewValue(suggestion.id, "time", event.target.value)}
            />
          </Field>
          <Field id={id("interviewer")} label="Interviewer">
            <input
              id={id("interviewer")}
              required
              value={fields.interviewer}
              onChange={(event) => setInterviewValue(suggestion.id, "interviewer", event.target.value)}
            />
          </Field>
          <Field id={id("location")} label="Location or link">
            <input
              id={id("location")}
              required
              value={fields.location_or_link}
              onChange={(event) => setInterviewValue(suggestion.id, "location_or_link", event.target.value)}
            />
          </Field>
        </div>
        <div className="jobs-actions">
          <Button type="button" onClick={() => void handleSuggestion(suggestion, "approve")}>
            Add to Calendar
          </Button>
          <Button type="button" variant="secondary" onClick={() => void handleSuggestion(suggestion, "dismiss")}>
            Dismiss
          </Button>
        </div>
      </article>
    );
  }

  const peopleKnown = ofKind("people_known");
  const agentQuestions = summary?.questions ?? [];
  const referrals = ofKind("referral_request");
  const comparisons = ofKind("comparison");
  const letters = ofKind("cover_letter");
  const hasResearch = ofKind("research").length > 0;
  const reports = ofKind("interview_reports");
  const recruiters = ofKind("recruiter");
  const currentReports = currentResearchItem(reports);
  const currentRecruiters = currentResearchItem(recruiters);
  const showResearchSections =
    hasResearch || reports.length > 0 || recruiters.length > 0 || researchSectionRunning;
  const questions = ofKind("practice_questions");
  const showQuestions = questions.length > 0 || application.status === "Interview";

  return (
    <div className="agent-panel">
      {error ? <StatusMessage kind="error" message={error} /> : null}
      {notice ? <StatusMessage kind="notice" message={notice} /> : null}
      {loading ? <StatusMessage kind="loading" message="Loading the job agent..." /> : null}
      {!status.writing ? <StatusMessage kind="notice" message={NOT_SET_UP} /> : null}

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
            <Button
              type="button"
              onClick={() =>
                void (safetyAction === "interview" ? handleNewQuestions(true) : handleResearch(true, true))
              }
            >
              Continue
            </Button>
            <Button
              type="button"
              variant="secondary"
              onClick={() => {
                setInstructionLines([]);
                setSafetyAction(null);
                setNotice("Stopped. The posting text was left unchanged.");
              }}
            >
              Stop
            </Button>
          </div>
        </div>
      ) : null}

      {summary ? (
        <div className="agent-section">
          <h5>Fit score</h5>
          {!summary.fit?.available ? (
            <p>Not available</p>
          ) : (
            <>
              {summary.fit.profile_note ? <p className="hint">{summary.fit.profile_note}</p> : null}
              {(summary.fit.parts ?? []).map((part) => (
                <article className="agent-card" key={part.id ?? part.kind}>
                  <p>
                    <strong>
                      {part.kind === "fit_skills" ? "Skills" : part.kind === "fit_experience" ? "Experience" : "Career goals"}
                    </strong>
                    {part.score != null ? ` · ${part.score}` : ""}
                  </p>
                  {part.reason ? <p>{part.reason}</p> : null}
                  {part.evidence ? <blockquote className="agent-quote">{part.evidence}</blockquote> : null}
                  {part.unscored_reason ? <p>{part.unscored_reason}</p> : null}
                  {part.state === "waiting" && part.id ? (
                    <div className="jobs-actions">
                      <Button type="button" onClick={() => void handleItem({ id: part.id, kind: part.kind } as AgentItem, "approve")}>
                        Approve
                      </Button>
                      <Button
                        type="button"
                        variant="secondary"
                        onClick={() => void handleItem({ id: part.id, kind: part.kind } as AgentItem, "discard")}
                      >
                        Discard
                      </Button>
                    </div>
                  ) : null}
                </article>
              ))}
              {summary.fit.total_state === "waiting" ? <p>The total is waiting for approval.</p> : null}
              {summary.fit.total_state === "final" ? (
                <p>
                  {summary.fit.label}: {summary.fit.total}
                </p>
              ) : null}
              {summary.fit.total_state === "not_available" ? <p>Total not available.</p> : null}
            </>
          )}
        </div>
      ) : null}

      {summary?.fit_checks ? (
        <div className="agent-section">
          <h5>Fit checks</h5>
          {(
            [
              ["Location", summary.fit_checks.location],
              ["Remote preference", summary.fit_checks.remote],
              ["Work authorization", summary.fit_checks.authorization],
            ] as const
          ).map(([label, check]) => (
            <p key={label}>
              {label}:{" "}
              {check.result === "conflict"
                ? "Conflict"
                : check.result === "no_conflict"
                  ? "No conflict"
                  : "Not checked"}
              {check.result === "conflict" && check.quote ? ` — ${check.quote}` : ""}
            </p>
          ))}
        </div>
      ) : null}

      {comparisons.length > 0 ? (
        <div className="agent-section">
          <h5>Resume comparison</h5>
          {comparisons.map(comparisonCard)}
        </div>
      ) : null}

      {showResearchSections ? (
        <div className="agent-section">
          <h5>Company research</h5>
          <div className="agent-grid">{RESEARCH_TOPICS.map(topicCard)}</div>
        </div>
      ) : null}

      {showResearchSections ? (
        <div className="agent-section">
          <h5>Interview reports</h5>
          <div className="agent-grid">{reportsCard(currentReports)}</div>
        </div>
      ) : null}

      {showResearchSections ? (
        <div className="agent-section">
          <h5>Recruiter</h5>
          {recruiterCard(currentRecruiters)}
        </div>
      ) : null}

      {afterResearch}

      {summary && summary.suggestions.length > 0 ? (
        <div className="agent-section">
          <h5>Suggestions</h5>
          {summary.suggestions.map(suggestionCard)}
        </div>
      ) : null}

      <h4>Job agent</h4>
      <p className="hint">The agent only prepares drafts and research. It never applies, sends, or posts anything.</p>

      {status.writing && summary ? (
        <div className="agent-controls">
          {researchRunning && running ? (
            <div className="agent-progress" role="status">
              <p className="agent-progress-label">
                {running.kind === "interview_prep"
                  ? "Practice questions are running"
                  : running.kind === "draft"
                    ? "Draft writing is running"
                    : "Research is running"}
              </p>
              <p>
                {running.kind === "interview_prep"
                  ? "Preparing practice questions…"
                  : running.kind === "draft"
                    ? "Writing drafts…"
                    : "Researching and scoring fit…"}{" "}
                {searchesUsed(running)}
                {running.kind === "research"
                  ? ` · ${running.actions_used ?? 0} of ${running.max_actions ?? 60} actions`
                  : ""}
              </p>
              {running.steps.length > 0 ? <p className="hint">{stepText(running.steps[running.steps.length - 1])}</p> : null}
              <div className="jobs-actions">
                <Button type="button" variant="secondary" onClick={() => void handleCancel()}>
                  Cancel
                </Button>
              </div>
            </div>
          ) : confirmRerun ? (
            <div className="agent-confirm" role="alertdialog" aria-label="Replace waiting items">
              <p>
                This will replace {summary.waiting_count} waiting items, including ones you edited. Approved items stay.
                Approved and discarded research sections stay as they are.
              </p>
              <div className="jobs-actions">
                <Button type="button" onClick={() => void handleResearch(true)}>
                  Start the run
                </Button>
                <Button type="button" variant="secondary" onClick={() => setConfirmRerun(false)}>
                  Go back
                </Button>
              </div>
            </div>
          ) : (
            <>
              {resumes.length > 0 ? (
                <Field id="agent-resume" label="Resume version">
                  <select id="agent-resume" value={resumeId} onChange={(event) => setResumeId(event.target.value)}>
                    {resumes.map((version) => (
                      <option key={version.id} value={version.id}>
                        {version.is_main ? `${version.original_name} (main)` : version.original_name}
                      </option>
                    ))}
                  </select>
                </Field>
              ) : null}
              {needs === "resume" ? (
                <p>
                  Add a resume first.{" "}
                  {onOpenResumes ? (
                    <Button type="button" variant="secondary" onClick={onOpenResumes}>
                      Go to the Resumes tab
                    </Button>
                  ) : null}
                </p>
              ) : null}
              {needs === "resume_text" ? (
                <Field id="agent-resume-text" label="Paste your resume text for this run">
                  <textarea
                    id="agent-resume-text"
                    rows={8}
                    value={resumeText}
                    onChange={(event) => setResumeText(event.target.value)}
                  />
                </Field>
              ) : null}
              <Field id="agent-search-provider" label="Search provider">
                <select
                  id="agent-search-provider"
                  value={searchProvider}
                  onChange={(event) => void handleSearchProvider(event.target.value)}
                >
                  {providerChoices.map((name) => (
                    <option key={name} value={name}>
                      {name === "tavily" ? "Tavily" : name}
                    </option>
                  ))}
                </select>
              </Field>
              <div className="jobs-actions">
                <Button type="button" onClick={() => void handleResearch()}>
                  Research and drafts
                </Button>
                {summary.runs.some((run) => run.kind === "research" && run.state !== "running") ? (
                  <Button type="button" onClick={() => void handleDraft()}>
                    Continue to drafting
                  </Button>
                ) : null}
              </div>
              {!searchReady ? <p className="hint">{RESEARCH_UNAVAILABLE}</p> : null}
            </>
          )}
        </div>
      ) : null}

      {stopped ? <StatusMessage kind={stopped.kind} message={stopped.text} /> : null}
      {lastRun?.research_mode === "standard" && lastRun.agent_failure ? (
        <StatusMessage
          kind="notice"
          message={`The agent stopped working, so the standard research steps were used. ${lastRun.agent_failure}`}
        />
      ) : null}

      {agentQuestions.length > 0 ? (
        <div className="agent-section">
          <h5>Questions from the agent</h5>
          {agentQuestions.map((question) => {
            const editing = question.state === "waiting" || editingAnswer === question.id;
            return (
              <article className="agent-card" key={question.id}>
                <p>{question.question}</p>
                {question.state === "answered" && !editing ? <p>{question.answer}</p> : null}
                {editing ? (
                  <>
                    <Field id={`agent-question-${question.id}`} label="Your answer">
                      <textarea
                        id={`agent-question-${question.id}`}
                        rows={3}
                        value={answerDrafts[question.id] ?? question.answer ?? ""}
                        onChange={(event) =>
                          setAnswerDrafts((current) => ({ ...current, [question.id]: event.target.value }))
                        }
                      />
                    </Field>
                    <p className="hint">Your answer is used the next time you run Research and drafts.</p>
                    <div className="jobs-actions">
                      <Button type="button" onClick={() => void handleQuestion(question, "answer")}>
                        Answer
                      </Button>
                      {question.state === "waiting" ? (
                        <Button type="button" variant="secondary" onClick={() => void handleQuestion(question, "skip")}>
                          Skip
                        </Button>
                      ) : null}
                    </div>
                  </>
                ) : (
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={() => {
                      setEditingAnswer(question.id);
                      setAnswerDrafts((current) => ({ ...current, [question.id]: question.answer ?? "" }));
                    }}
                  >
                    Edit answer
                  </Button>
                )}
                {questionErrors[question.id] ? <StatusMessage kind="error" message={questionErrors[question.id]} /> : null}
              </article>
            );
          })}
        </div>
      ) : null}

      {peopleKnown.length > 0 ? (
        <div className="agent-section">
          <h5>People you know</h5>
          {peopleKnown.map((item) => {
            const people = item.payload.people ?? [];
            return (
              <article className="agent-card" key={item.id}>
                {stateLabel(item)}
                {reusedLine(item)}
                {people.length === 0 ? (
                  <p>Not found.</p>
                ) : (
                  <ul className="agent-list">
                    {people.map((person) => (
                      <li key={person.person_id}>
                        <p>
                          <strong>{person.name}</strong>
                          {person.company ? ` · ${person.company}` : ""}
                        </p>
                        {person.how_known ? <p className="hint">{person.how_known}</p> : null}
                        <p>{person.statement}</p>
                        {person.supporting_text ? (
                          <blockquote className="agent-quote">{person.supporting_text}</blockquote>
                        ) : null}
                      </li>
                    ))}
                  </ul>
                )}
                {itemActions(item, "People you know")}
              </article>
            );
          })}
        </div>
      ) : null}

      {summary ? (
        <div className="agent-section">
          <h5>Saved copy</h5>
          {!summary.applied_copy?.available ? (
            <p>Not available</p>
          ) : (
            <>
              <p>Applied on {summary.applied_copy.applied_on}</p>
              <p>Posting</p>
              <pre>{summary.applied_copy.posting_text}</pre>
              <p>Resume</p>
              <pre>{summary.applied_copy.resume_text?.trim() ? summary.applied_copy.resume_text : "Not available"}</pre>
              <p>Letter</p>
              <pre>{summary.applied_copy.letter_text?.trim() ? summary.applied_copy.letter_text : "Not available"}</pre>
            </>
          )}
          {usedCopy ? <p>Used the copy saved when this job was marked Applied.</p> : null}
        </div>
      ) : null}

      {!loading && summary && runs.length === 0 && items.length === 0 ? (
        <StatusMessage kind="empty" message="No research yet. Click Research and drafts to start." />
      ) : null}

      {referrals.length > 0 ? (
        <div className="agent-section">
          <h5>Referral requests</h5>
          {referrals.map(referralCard)}
        </div>
      ) : null}

      {letters.length > 0 ? (
        <div className="agent-section">
          <h5>Cover letter</h5>
          {letters.map(coverLetterCard)}
        </div>
      ) : null}

      {showQuestions && (status.writing || questions.length > 0) ? (
        <div className="agent-section">
          <h5>Practice questions</h5>
          {questions.map(questionsCard)}
          {status.writing && !researchRunning ? (
            <div className="jobs-actions">
              <Button type="button" variant="secondary" onClick={() => void handleNewQuestions()}>
                Get new questions
              </Button>
            </div>
          ) : null}
        </div>
      ) : null}

      {runs.length > 0 ? (
        <div className="agent-section">
          <Button type="button" variant="secondary" aria-expanded={showLog} onClick={() => setShowLog((open) => !open)}>
            What the agent did
          </Button>
          {showLog ? (
            <ul className="agent-runs">
              {runs.map((run) => (
                <li key={run.id}>
                  <p>
                    <strong>{RUN_KIND_LABELS[run.kind]}</strong> · {formatStart(run.started_at)} ·{" "}
                    {STATE_LABELS[run.state]} · {searchesUsed(run)}
                    {run.finish_reason ? ` · Finished: ${run.finish_reason}` : ""}
                  </p>
                  <Button
                    type="button"
                    variant="secondary"
                    aria-expanded={openRun?.id === run.id}
                    onClick={() => void openRunSteps(run)}
                  >
                    {openRun?.id === run.id ? "Hide steps" : "Show steps"}
                    <span className="visually-hidden">
                      {" "}
                      for {RUN_KIND_LABELS[run.kind]} at {formatStart(run.started_at)}
                    </span>
                  </Button>
                  {openRun?.id === run.id ? <RunSteps run={openRun} /> : null}
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
