# Implementation Plan: Voice Dictation

**Branch**: `008-voice-dictation` | **Date**: 2026-12-23 | **Spec**: [spec.md](./spec.md)

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add voice dictation to the Journals text box. A microphone button sits inside the box. Spoken English (US) words appear as the user speaks and are inserted at the cursor without replacing existing text. Listening continues through short pauses and stops when the user stops it, switches sections, or leaves the page.

Technical approach: use the browser Web Speech API, with the webkit prefix fallback. Build one reusable dictation control. Use on-device recognition when available. Ask the user before falling back to the online service. No new library and no paid service.

## Technical Context

**Language/Version**: Backend Python 3.12; frontend TypeScript with React; Node.js 22.x (>= 22.12)

**Primary Dependencies**: Existing FastAPI, React, Vite, and `@vitejs/plugin-react`. Speech recognition uses the browser Web Speech API. No new dependencies.

**Storage**: Existing journal entries. Dictation does not store audio. A browser preference may remember whether the user allowed online fallback.

**Testing**: Vitest + jsdom for frontend. Existing pytest suite remains unchanged unless a journal save regression appears.

**Target Platform**: Local macOS 12.5, localhost only, no Docker. Browser support includes Safari 15.6, which uses `webkitSpeechRecognition`.

**Project Type**: Local web application with separate backend and frontend

**Performance Goals**: A user can start dictation, speak a short sentence, stop, and save the journal in under 1 minute when microphone access is allowed.

**Constraints**: Constitution stack only; no secrets in code or git; no new library; no paid speech service; WCAG AA contrast; usable at 375px and 1440px; reuse shared components; do not store audio; ask before online fallback

**Scale/Scope**: One local user; the Journals text box first, using one reusable dictation control

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Status | Evidence |
| --- | --- | --- |
| Python 3.12 | Pass | Backend remains on `python3.12` |
| Automated tests for every feature | Pass | Vitest covers dictation start, insertion, stopping, fallback consent, and unsupported browsers |
| No secrets in code or git | Pass | No speech service key is added |
| Local macOS 12.5 without Docker | Pass | Uses the browser speech API already present in Safari 15.6 |
| Simplicity and few dependencies | Pass | Browser API only; one reusable control |
| UI design | Pass | Existing shared components, WCAG AA contrast, and 375px and 1440px layouts |
| Approved technology stack | Pass | FastAPI, React, TypeScript, Vite, SQLite, pytest, Vitest |
| No unapproved frameworks | Pass | No new libraries |

Post-design re-check: still Pass.

## Project Structure

### Documentation (this feature)

```text
specs/008-voice-dictation/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── ui.md
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── components/
│   │   ├── Journals.tsx
│   │   └── shared/
│   │       └── Dictation.tsx
│   └── styles.css
└── tests/
    └── dictation.test.tsx

backend/                 # unchanged; journals still save through the existing save action
```

**Structure Decision**: Keep the existing web application layout. Add one reusable dictation control and use it in Journals.

## Implementation notes

- Use `SpeechRecognition`, with `webkitSpeechRecognition` when the unprefixed API is missing.
- Set the language to `en-US`.
- Use on-device recognition when the browser reports that English (US) is available on the device.
- If on-device recognition is not available, ask before starting online recognition. Do not start listening if the user declines.
- Insert spoken words at the cursor and never replace or delete text that is already there.
- Keep listening through short pauses until the user stops dictation.
- Show a clear listening state, following `docs/design/DESIGN.md`.
- Stop listening when the user switches sections or leaves the page.
- Show clear messages for denied microphone access, a failed connection, and no speech heard.
- Hide the microphone button when speech recognition is unsupported.
- Do not record or store audio in the app.
- Keep Save journal as the way journal text is saved.
- Keep the rule that each nav link shows only its own section.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations.
