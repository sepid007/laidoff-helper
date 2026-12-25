# Implementation Plan: Money Runway

**Branch**: `011-money-runway` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add a Money section that shows only itself. The user saves savings, how many weeks to calculate, severance, unemployment, other income, bills, and spendings. The helper calculates the runway week by week from those numbers and shows weeks covered, the run-out date, and short weeks, both with unemployment and without it. The user can try a bill change without saving it, confirm spending cuts, review amount suggestions from a document, read an explanation of the calculated result, and draft a hardship request to edit and send themselves.

Technical approach: keep the runway calculator in backend Python and test it with known answers. Save Money details in SQLite. Read document text locally, hide account numbers, and call `gpt-6-luna` over HTTP only for suggestions, explanations, and hardship drafts. Tests use a fake model. No bank connection, letter sending, or investment advice.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, and SQLite. Add `pypdf` for PDF text and `python-docx` for `.docx` text. Model calls use the Python standard library. No new framework and no OpenAI SDK.

**Storage**: Existing SQLite database for Money settings, income, bills, spendings, Money uploads, and saved hardship draft text. Existing termination files stay in `data/uploads`.

**Testing**: pytest for runway known answers, spending savings, what-if isolation, suggestion confirmation, redaction, and draft checks. Vitest for the Money section, exclusive navigation, disclaimer, and form behavior.

**Target Platform**: Local macOS 12.5, localhost only, no Docker

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can enter Money details and see a runway in under 5 minutes, and can answer the spending questions and see possible savings in under 5 minutes.

**Constraints**: Constitution stack; calculation uses entered numbers only; account numbers hidden before any model call; secrets stay in `.env`; WCAG AA contrast; usable at 375px and 1440px; follow `docs/design/DESIGN.md`

**Scale/Scope**: One local user; one Money section with runway, spending cuts, document suggestions, explanation, and hardship drafts

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | The calculator, storage, text reading, and model call stay on Python 3.12 |
| Automated tests for every feature | Pass | pytest covers known runway answers, cut savings, what-if, suggestions, and drafts. Vitest covers the Money page |
| No secrets in code or git | Pass | `OPENAI_API_KEY` stays in `.env`. `.env.example` holds an empty placeholder |
| Local macOS 12.5 without Docker | Pass | The feature runs in the existing local app |
| Simplicity and few dependencies | Pass | `pypdf` and `python-docx` are the only new libraries, used only to read document text |
| UI design | Pass | Money reuses the shared panel, field, button, and status components, and stays usable at 375px and 1440px |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, and Vitest remain the stack |
| No unapproved frameworks | Pass | No new application framework or model SDK is added |

Post-design re-check: still Pass. The data model stores Money records in SQLite. The API contract keeps the runway on the server and keeps what-if and unconfirmed suggestions from changing saved records. The UI contract keeps Money exclusive, shows the disclaimer, and reuses shared components.

## Project Structure

### Documentation (this feature)

```text
specs/011-money-runway/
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
│   │   └── money.py
│   ├── db.py
│   ├── main.py
│   ├── models.py
│   ├── money_calc.py
│   ├── money_text.py
│   └── money_ai.py
├── requirements.txt
└── tests/
    └── test_money.py

frontend/
├── src/
│   ├── App.tsx
│   ├── api.ts
│   ├── components/
│   │   ├── Money.tsx
│   │   └── NavBar.tsx
│   └── styles.css
└── tests/
    └── money.test.tsx
```

**Structure Decision**: Keep the existing web application layout. Add Money as its own backend module and frontend section. Leave Profile, Termination files, Checklist, Journals, and Calendar behavior unchanged, except for the new Money navigation link and exclusive `#money` section.

## Implementation notes

- Require a saved profile with a name before Money can be used.
- Add Money to the navigation bar. Choosing it shows only the Money section.
- Save current savings and a whole number of weeks of at least 1. Do not calculate a runway until both are saved.
- Store each severance payment as an after-tax amount and a pay date. The user can save more than one.
- Store unemployment as one weekly amount with a start date and an end date.
- Store each other-income item as an amount and the date it arrives.
- Store each bill with amount, due date, frequency, lender, and must-pay or can-wait. Leave can-wait bills out of the runway.
- Ask about subscriptions, memberships, dining out, shopping, transportation, and other spending. A skipped question saves nothing.
- Store each spending with name, amount, frequency, payment date, can-cut, and counts-in-runway.
- Calculate Monday-through-Sunday weeks from the current week, for the chosen week count. Use the rules in [research.md](./research.md).
- Show weeks covered, the run-out date, and short weeks with unemployment and without unemployment.
- Show `Estimate only, not financial advice.` whenever results are shown.
- Apply what-if bill changes only to that calculation.
- Show monthly savings for can-cut spendings. Change the runway only after the user confirms a cut, and only when that spending was counted in the runway.
- Accept a new Money upload or an existing termination file. Return suggestions with source lines. Save a suggestion only after confirmation.
- Hide account numbers before suggestions, explanations, or hardship drafts are requested.
- Explain only the calculated numbers. Reject an explanation that adds an amount or date.
- Draft a hardship request from the user's facts only. Let the user edit it. Do not send it.
- When `OPENAI_API_KEY` is missing, keep the runway and spending questions available and say the writing help is not set up.
- Read text from `.txt`, `.rtf`, `.odt`, text PDFs, and `.docx`. When a file has no usable text, say no amounts were found.
- Keep amounts in whole cents. Use US dollars on the page.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations. `pypdf` and `python-docx` are supporting libraries for document text, which the current stack cannot read. They are not new application frameworks.
