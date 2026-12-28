# Implementation Plan: Job Application Agent

**Branch**: `014-job-application-agent` | **Date**: 2026-12-26 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add a job application agent to Jobs. Prepare reads a pasted job link or text and fills the application form for the user to confirm, with no web searches. After the application is saved, a Research and drafts run compares the resume with the job, drafts a one-page cover letter, researches the company, finds interview reports and recruiters, and drafts referral requests to known people first. It uses at most 15 searches and 10 minutes. Everything waits for approval, every fact has a source and date, and the agent never applies, sends, or signs in. Changes to Applied and Interview produce a follow-up suggestion, practice questions, and an Interview event proposal.

Technical approach: a fixed pipeline in backend Python decides every search and page read. The writing model only reads data and returns JSON, and has no tools. Web search uses the Brave Search API through `urllib`. Pages are read with `urllib`, `robots.txt` is respected, and sign-in pages are skipped. Long runs work in a background thread with state and log steps saved in SQLite, and the page polls them. Contact details are removed before text leaves the computer and added back locally. Code checks every resume quote, number, date, and source link before a draft is shown as ready. Cover letters download as Word through the existing `python-docx` and as PDF through the existing PDF writer.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, and SQLite. Existing `python-docx` and `pypdf` for reading resumes and writing the Word letter. Standard library `urllib`, `html.parser`, `urllib.robotparser`, `threading`, and `json`. Outside services: the existing OpenAI writing service and the Brave Search API, both with keys in the local `.env`. No new package and no new framework.

**Storage**: Existing SQLite database. Add `agent_runs`, `agent_run_steps`, `agent_items`, and `agent_suggestions`. No existing table changes.

**Testing**: pytest with fake writing, search, page reader, clock, and thread starter, so no test uses the network. Vitest with fetch mocks for the Prepare flow, agent panel, polling, approvals, and suggestions.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: Prepare returns filled fields in under 2 minutes, usually within 30 seconds. A Research and drafts run stops by 10 minutes. The agent panel polls every 2 seconds while a run is running.

**Constraints**: At most 15 searches per Research and drafts run and 0 for Prepare and Interview prep. A 10-minute run limit. No sign-in, sending, posting, or applying. Page text is data. Contact details never leave the computer. No secrets in code or git. WCAG AA contrast. Usable at 375px and 1440px. Follow `docs/design/DESIGN.md`. Reuse shared components.

**Scale/Scope**: One local user. Tens of runs per month, each reading up to 20 pages and making up to about 15 model calls. All results stay in the local database.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Pipeline, web reading, checks, and files use Python 3.12 standard library, FastAPI, and installed packages |
| Automated tests for every feature | Pass | pytest covers every FR with fakes for outside services. Vitest covers the agent UI |
| No secrets in code or git | Pass | `BRAVE_SEARCH_API_KEY` and `OPENAI_API_KEY` come from the ignored `.env`. `.env.example` lists the names with empty values. The status endpoint returns only true or false |
| Local macOS 12.5 without Docker | Pass | Runs in the existing local backend. The background worker is a Python thread |
| Simplicity and few dependencies | Pass | No new package. Brave is called with `urllib`. HTML is read with `html.parser`. The Word and PDF writers already exist |
| UI design | Pass | Reuses Panel, Field, Button, StatusMessage, the application form, and Jobs table styles, and works at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, and Vitest |
| No unapproved frameworks | Pass | No agent framework, browser automation, or task queue |

Post-design re-check: still Pass. The data model adds four SQLite tables. The API contract keeps every rule on the server, including approval, the search budget, the time limit, and email removal. The UI contract reuses shared components and the existing application form. The Brave Search API is an outside web service called with the standard library, not a package or framework.

## Project Structure

### Documentation (this feature)

```text
specs/014-job-application-agent/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   └── ui.md
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── api/
│   │   ├── jobs.py            # status change and create hooks for suggestions
│   │   └── jobs_agent.py      # new agent routes
│   ├── agent_text.py          # new: contact removal, placeholders, claim and quote checks
│   ├── agent_web.py           # new: Brave search, page reading, robots, sign-in skip
│   ├── db.py                  # new agent tables and helpers
│   ├── jobs_agent.py          # new: Prepare, Research and drafts, Interview prep, budget, worker
│   ├── jobs_letter.py         # new: one-page cover letter Word and PDF
│   ├── jobs_pdf.py            # share page and text helpers with the letter
│   ├── main.py                # register router; mark interrupted runs failed at startup
│   ├── models.py
│   └── money_ai.py            # optional timeout on the real request
└── tests/
    ├── test_jobs_agent.py
    ├── test_agent_text.py
    └── test_agent_web.py

frontend/
├── src/
│   ├── api.ts
│   ├── components/
│   │   ├── JobsApplications.tsx   # Prepare panel and agent panel placement
│   │   ├── JobsPrepare.tsx        # new
│   │   └── JobsAgent.tsx          # new
│   └── styles.css
└── tests/
    └── jobs_agent.test.tsx

.env.example                       # add BRAVE_SEARCH_API_KEY=
```

**Structure Decision**: Keep the existing web application layout and the Jobs section. Put web access in `agent_web.py` and text safety in `agent_text.py`, so both can be tested without runs or the API. Put the run pipeline in `jobs_agent.py` and its routes in a separate router, so `api/jobs.py` only gains the status-change hooks. Reuse `money_ai.complete`, `money_text.extract_text`, Calendar event validation and `sync_reminders`, the People company match, and the application form.

## Implementation notes

- Gate every agent route on a saved profile name, like Jobs.
- Prepare: read the link with `agent_web`. Use a schema.org `JobPosting` block when present, else ask the model for the fields as JSON from the page text. Unreadable, sign-in, or non-posting pages return `link_unreadable`. Make 0 searches. Save the run and log, not the application.
- Research and drafts order: referral requests, comparison, cover letter, company research, interview reports, recruiter. Save each section's items as soon as it finishes, so a stop keeps finished work. Searches follow the fixed plan in [research.md](./research.md).
- Every network call and model call gets a timeout no longer than the time left before 10 minutes. Check the cancel flag and the deadline before each step.
- Remove contact details from resume text before any model call, and never put profile values in search words. Fill placeholders only when returning or downloading.
- Drop any source link not found by this run, any email address in any payload, and any resume quote not in the resume. Mark drafts that fail the number, date, or claim check, or the one-page check, as `check_failed`.
- Approving, editing, and discarding follow the item state rules in [data-model.md](./data-model.md). Only approved cover letters download.
- Make suggestions right after the status change is saved, unique per change and kind. Approve through Calendar validation with the default 1 hour reminder.
- Never submit, send, post, or sign in. No route sends email except the existing Calendar reminder emails for approved events.
- Show loading, empty, not-set-up, and error states. Keep cards and tables usable at 375px.

## Complexity Tracking

No constitution violations. The background thread, HTML reader, and robots check use the standard library instead of new packages, which follows Principle V.
