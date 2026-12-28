# Quickstart: Jobs Research Agent

How to check that the research agent works, from automated tests to a real run.

## Prerequisites

- macOS 12.5, the project's `.venv` with Python 3.12, and Node.js 22 for the frontend.
- Install the new backend packages once, which needs network access:

  ```bash
  .venv/bin/pip install -r backend/requirements.txt
  ```

- `.env` (never committed) has `OPENAI_API_KEY` and `TAVILY_API_KEY` for real runs. Automated tests use fake search results and do not spend Tavily credits. For tracing, also set `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`, plus `LANGFUSE_BASE_URL` if you don't use the default Langfuse Cloud region. Leave `LANGSMITH_TRACING` unset.
- For manual checks, use a throwaway data folder so your real Jobs data is not touched: `export LAIDOFF_DATA_DIR=/tmp/laidoff-agent-check`.

## 1. Automated tests (no network, no keys)

```bash
.venv/bin/python -m pytest backend/tests -q
cd frontend && npx vitest run && npx tsc --noEmit
```

Expected: all tests pass. The new graph tests use a scripted model and fake web, and cover these cases, each mapped to the spec:

| Check | Spec |
| --- | --- |
| The app runs the scripted tool calls in the script's order, and a script that reacts to an empty search tries a new query | US1, SC-001 |
| A 16th search, a 21st page, an unknown tool, a link only seen in page text, a made-up source, a quote not on the page, a recruiter email, and a search with the user's name are each refused or rejected and logged | US2, SC-003, SC-004, SC-005 |
| The loop ends at 60 actions and at 10 minutes, and keeps the kept findings | FR-007, FR-008, SC-002 |
| Every step logs action, input, reason or "No reason given", and result | US3, SC-006 |
| One model error is retried; two errors, or 3 refusals in a row, switch to the standard steps with the notice, within the search and time left | US4, SC-007 |
| A question is saved without waiting; answered questions go to the next run; skipped and waiting ones don't | US5, SC-010 |
| People results to the model hold only name, company, and how known; matching People always get referral drafts | US6, SC-009 |
| Approved sections go to the next run's context and stay unchanged | FR-017a, SC-011 |
| The trace mask removes resume text, profile details, People names, emails, and phones; no keys means no tracing | Research R14 |

## 2. Manual run with real keys

1. Start the backend and frontend as usual. Check `GET /api/jobs/agent/status`: it should show `writing` and `search` as true, and `tracing` as true only if the Langfuse keys are set.
2. In Jobs, save an application for a well-known company with a readable resume. Add one person in People with the same company.
3. Click **Research and drafts**. Watch the progress line show searches out of 15 and actions out of 60.
4. When it ends, open **What the agent did**. Expect each step to show an action, its input, a reason, and a result, with a final "Finished" step showing the agent's reason. Expect fewer searches than the fixed pipeline used when the first results are good.
5. Check that each section shows facts with a source link, a date, and supporting text, or "Not found". Check that People you know comes first and a referral draft exists for the person you added. Nothing is approved yet.
6. If the agent asked a question, answer it, run **Research and drafts** again, and confirm the log shows the answer was given and that approved sections were not changed.

## 3. Tracing check (optional)

With Langfuse keys set, open the run's trace in Langfuse. Expect the agent and tool spans, with `[resume]`, `[my name]`, `[my email]`, `[my phone]`, `[person]`, `[email]`, and `[phone]` in place of personal data. Expect no resume text and no People contact details anywhere in the trace.

## 4. Fallback check

Set `OPENAI_API_KEY` to an invalid value in a throwaway environment, start the backend, and run research. Expect the notice "The agent stopped working, so the standard research steps were used." with the reason. The drafts will also fail to write, as today, and say so.
