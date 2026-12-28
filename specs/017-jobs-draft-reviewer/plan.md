# Implementation Plan: Jobs Draft Reviewer

**Branch**: `017-jobs-draft-reviewer` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

After Continue to drafting writes a cover letter or a referral request, a separate reviewer with a fresh context reads that draft as the hiring manager and returns specific edits. Python rejects an edit that adds an unsupported fact, the drafter may use the remaining edits in one revision, and the user sees the text before and after with the reasons for the changes that were made. Python then checks for 5 or more copied words, rewrites once, and shows any stretch still left. The existing claim check runs last on the agent text. The user can edit a draft that failed that check, and a new fact in the user's own edit is warned and may be kept and approved. If the reviewer fails, the first draft is shown and marked not reviewed.

Technical approach: keep the draft run and add the review inside it, after each cover letter and referral request is written and before that draft is shown. The reviewer is one writing-service call with no tools and with only the allowed reading set. Fact rejection, copied-wording detection, and the user-edit warning are plain Python. Review details are stored in the existing draft item payload. No new package, table, or route. Details are in [research.md](./research.md).

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x

**Primary Dependencies**: Existing FastAPI, React, Vite, SQLite, and the current writing service. No new packages.

**Storage**: Existing SQLite. No new table or column. Review, rejection, copied-stretch, and warning details are added keys on the existing `agent_items.payload` JSON for cover letters and referral requests. See [data-model.md](./data-model.md).

**Testing**: pytest with the existing FakeWriter, clock, and `run_now`. Vitest for before-and-after review, rejected edits, copied stretches, the not-reviewed message, the new-fact warning, and Edit on a failed draft. No network in automated tests.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**:
- Each cover letter or referral request adds at most one review call, one revision call, and one copied-wording rewrite, then the existing claim check.
- The copied-wording check and the new-fact check are local and run on the draft text.
- A draft run stays outside the research run's 10-minute limit, as it is today.

**Constraints**:
- The reviewer only reads. It does not search, browse, send, apply, or write the revised draft.
- The reviewer does not receive the drafter's instructions, notes, or reasoning.
- Facts about the user must be in the resume. The posting may support the company, the role, and what the job asks for. Approved research may support a company fact. Waiting research does not.
- The drafter may leave an allowed edit unused. Only changes actually made are shown.
- A copied stretch is ignored only when those words appear in the posting only as a job title, a name, or a skill list.
- Nothing is saved as approved or sent without the user's approval.
- Stored changes only add. EDD, exports, People, Money, research, fit, safety, saved copies, and follow-ups stay unchanged.
- WCAG AA, usable at 375px and 1440px. No secrets in code or git.

**Scale/Scope**: One local user. Tens of applications. Each draft run reviews one cover letter and one referral request per known person at that company.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| I. Python 3.12 | Pass | No new runtime or package. Backend stays on Python 3.12 |
| II. Automated tests | Pass | Every new rule maps to pytest or Vitest in [quickstart.md](./quickstart.md) |
| III. No secrets in code or git | Pass | Uses the existing `.env` key only. No new secret |
| IV. macOS 12.5 without Docker | Pass | Local SQLite and the current host setup. No container |
| V. Simplicity and few dependencies | Pass | No new dependency. Review storage reuses the item payload. Checks are plain Python |
| VI. UI design | Pass | Reuses `Button`, `Field`, `Panel`, and `StatusMessage`. See [contracts/ui.md](./contracts/ui.md) |
| Approved stack and no unapproved frameworks | Pass | No new framework |

Post-design re-check: still Pass. The data model adds payload keys only. Fact rejection and copied-wording checks stay on the server. The UI contract reuses shared components and does not change EDD, exports, People, or Money.

## Project Structure

### Documentation (this feature)

```text
specs/017-jobs-draft-reviewer/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── api.md
│   ├── ui.md
│   └── flow.md
└── tasks.md             # created later by /speckit-tasks
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── jobs_review.py        # new: fact support, reviewer-edit rejection, copied stretches, user-edit warning
│   ├── jobs_agent.py         # review, one revision, rewrite, then the existing claim check
│   ├── models.py             # item payload may carry review fields; edit of a failed draft
│   └── api/
│       └── jobs_agent.py     # allow edit of a failed cover letter or referral; approve only after that edit
└── tests/
    ├── test_jobs_review.py   # new: fact rejection, copied stretches, warnings
    └── test_jobs_agent.py    # review flow, failure, claim check last, older drafts

frontend/
├── src/
│   ├── api.ts
│   └── components/JobsAgent.tsx
└── tests/
    └── jobs_agent.test.tsx
```

**Structure Decision**: Keep the existing web application layout. Put fact support, reviewer-edit rejection, copied-wording detection, and the user-edit warning in `jobs_review.py` so they can be tested without the API. Keep `jobs_agent.py` as the draft-run owner. Do not change EDD, export, People, Money, research, or fit modules.

## Complexity Tracking

No constitution violations. No new dependency or framework.

## Implementation notes

- FakeWriter needs default replies for `draft_review`, `draft_revise`, and `draft_uncopy`. The default review returns no edits, so existing cover-letter and referral tests still see today's letter text and then the existing claim check.
- A draft written before this feature has no review payload. The page shows that draft as it is and does not invent a review.
- The existing claim check keeps its current number and resume-quote rules for agent text. The broader source rule applies to the reviewer, to rejected reviewer edits, and to the warning on the user's own edit.
- A failed claim check still cannot be approved as the agent wrote it. Edit is added for cover letters and referral requests. After the user saves an edit, the draft waits and may be approved even if a warning is shown.
- Practice questions, the resume comparison, and research sections are not reviewed.
