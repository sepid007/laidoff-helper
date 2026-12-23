<!--
Sync Impact Report
- Version change: 1.1.0 → 1.2.0
- Modified principles: none (all existing principles retained unchanged)
- Added sections:
  - VI. UI Design
- Removed sections: none
- Follow-up TODOs:
  - docs/design/DESIGN.md is currently empty.
  - AGENTS.md and specs.md were not found. Existing feature plan.md and
    spec.md files under specs/ remain the referenced plans and specifications.
- Related updates: Development Workflow and Governance now require UI work
  to follow the design document, WCAG AA contrast, the required viewport
  widths, and shared components.
-->

# LaidOff Helper Constitution

## Core Principles

### I. Python 3.12
The project MUST be implemented in Python 3.12. Runtime, tooling, and
dependency choices MUST remain compatible with CPython 3.12. Features
MUST NOT require a later Python version unless this constitution is
amended.

**Rationale**: A single declared language version keeps local setup,
tests, and dependency resolution reproducible.

### II. Automated Tests for Every Feature (NON-NEGOTIABLE)
Every feature MUST have automated tests that verify its specified
behavior. A feature MUST NOT be considered complete until those tests
exist and pass. Tests MUST be runnable locally with the project's
standard test command.

**Rationale**: Automated tests are the acceptance gate for each feature
and the regression net for later changes.

### III. No Secrets in Code or Git (NON-NEGOTIABLE)
Secrets, credentials, API keys, tokens, and private keys MUST NOT appear
in source code, committed files, examples, tests, or git history. Secret
values MUST be supplied at runtime from the local environment or from
untracked local files. Repositories MUST ignore secret-bearing local
files.

**Rationale**: Secrets in code or git are durable leaks. Keeping them
out of the repository is a hard security requirement.

### IV. Local macOS 12.5 Execution Without Docker (NON-NEGOTIABLE)
The project MUST run locally on macOS 12.5. Setup, development, and
automated tests MUST NOT require Docker or any other container runtime.
A developer on macOS 12.5 MUST be able to install dependencies and run
the project and its tests on the host machine.

**Rationale**: The supported development environment is local macOS 12.5.
Container-only workflows would make the project unusable on that host.

### V. Simplicity and Few Dependencies
Solutions MUST prefer the simplest design that meets the current
requirement. The project MUST keep third-party dependencies few and
MUST prefer the Python standard library when it is sufficient. Each new
dependency MUST be justified by a need the current stack cannot meet
without disproportionate complexity.

**Rationale**: Fewer moving parts keep local macOS 12.5 setup reliable
and reduce maintenance, upgrade, and supply-chain risk.

### VI. UI Design
All UI MUST follow `docs/design/DESIGN.md`. UI colors MUST meet WCAG AA
contrast. Every UI MUST work at viewport widths of 375px and 1440px.
Repeated interface patterns MUST reuse shared components.

- Text and non-text UI MUST meet WCAG 2.2 Level AA contrast: at least
  4.5:1 for normal text, at least 3:1 for large text, and at least 3:1
  for user-interface components and graphical objects.
- At 375px and at 1440px, every UI MUST remain usable, and its content
  and controls MUST remain reachable without loss of function.
- When an existing shared component already provides a needed UI
  pattern, that shared component MUST be reused instead of creating a
  duplicate.
- UI work MUST respect `AGENTS.md` when that file exists, the existing
  feature `plan.md` files, and the existing feature specifications under
  `specs/`. A UI change MUST NOT contradict those documents.

**Rationale**: One design source, readable contrast, usable narrow and
wide layouts, and reused components keep the interface consistent and
accessible.

## Technology and Runtime Constraints

- Language: Python 3.12.
- Target host: macOS 12.5, local execution.
- Container runtimes, including Docker, MUST NOT be required to run,
  develop, or test the project.
- Third-party packages MUST support Python 3.12 on macOS 12.5.
- Configuration that includes secrets MUST stay out of version control.
- Documentation and setup steps MUST describe a local, non-Docker path
  that works on macOS 12.5.
- Application frameworks, libraries used as frameworks, and test runners
  MUST come from the approved Technology Stack unless the project owner
  has given explicit approval.

## Technology Stack

The approved stack is:

- Backend: Python 3.12 with FastAPI.
- Frontend: React with TypeScript and Vite.
- Database: SQLite for local development.
- Tests: pytest for backend tests and Vitest for frontend tests.

The backend MUST use Python 3.12 and FastAPI. The frontend MUST use
React, TypeScript, and Vite. Local development MUST use SQLite.
Backend automated tests MUST use pytest. Frontend automated tests MUST
use Vitest.

Additional frameworks MUST NOT be added without explicit approval from
the project owner. Approval MUST be recorded before the new framework
is introduced. Supporting libraries required to use the approved stack
MAY be added only when they comply with Principle V and the runtime
constraints above.

**Rationale**: A fixed, small stack keeps local setup, tests, and
reviews predictable and prevents unapproved framework growth.

## Development Workflow

1. Specify the feature behavior before implementation.
2. Add automated tests that cover the feature's specified behavior.
3. Implement the simplest change that makes those tests pass.
4. Confirm the feature and its tests run locally on macOS 12.5 without
   Docker.
5. Confirm the change introduces no secrets into code or git history.
6. Confirm any new dependency is necessary and compatible with Python
   3.12 on macOS 12.5.
7. Confirm the change uses only the approved Technology Stack, unless
   the project owner has explicitly approved an additional framework.
8. Confirm UI changes follow `docs/design/DESIGN.md`, meet WCAG AA
   contrast, work at 375px and 1440px, reuse shared components, and
   respect `AGENTS.md` when that file exists, the existing feature
   `plan.md` files, and the existing feature specifications under
   `specs/`.

A feature is incomplete if any of these gates fail.

## Governance

This constitution supersedes informal practices for LaidOff Helper.

Amendments MUST be proposed as a documented change to
`.specify/memory/constitution.md`, including the rationale and the
intended version bump. The amended text MUST replace every placeholder,
keep principles testable, and update the version and last-amended date.

Versioning follows semantic versioning:

- MAJOR: backward-incompatible governance changes, or removal or
  redefinition of a principle.
- MINOR: a new principle or section, or materially expanded guidance.
- PATCH: clarifications, wording fixes, and other non-semantic edits.

Compliance review MUST check plans, tasks, and implementations against
these principles before a feature is accepted. Complexity, extra
dependencies, unapproved frameworks, Docker requirements, missing tests,
secret material, and UI that ignores `docs/design/DESIGN.md`, fails
WCAG AA contrast, fails at 375px or 1440px, or duplicates a shared
component MUST be treated as constitution violations until corrected or
until an amendment explicitly changes the rule.

**Version**: 1.2.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-23
