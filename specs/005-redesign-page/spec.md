# Feature Specification: Redesign Page

**Feature Branch**: `005-redesign-page`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "Redesign the page.  Keep all current behavior. Include loading, empty and error states."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See a redesigned page (Priority: P1)

The user opens LaidOff Helper and sees a redesigned page for the profile, termination files, and first-week checklist. The page follows the design direction in `docs/design/DESIGN.md` and the reference images beside it. Every action the user can already take still works the same way.

**Why this priority**: A clearer, consistent page makes the existing profile, files, and checklist easier to use without changing what those parts do.

**Independent Test**: Open the page at a narrow width and at a wide width, use the profile, files, and checklist, and confirm the redesigned page still performs the same actions as before.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user opens it, **Then** the profile, termination files, and first-week checklist use the redesigned visual style.
2. **Given** the redesigned page, **When** the user saves a profile, uploads or removes a termination file, or uses the checklist, **Then** each of those actions behaves as it did before the redesign.
3. **Given** the redesigned page, **When** the user views it at a width of 375px or 1440px, **Then** the content and controls remain usable and reachable.
4. **Given** the redesigned page, **When** the user reads text or uses a control, **Then** the colors meet WCAG AA contrast.
5. **Given** repeated controls on the redesigned page, **When** the user compares them across profile, files, and checklist, **Then** the same kind of control looks and behaves the same.

---

### User Story 2 - Know when the page is loading (Priority: P1)

While the page or one of its sections is loading, the user sees a loading state so it is clear that information is still arriving.

**Why this priority**: A loading state prevents a blank or incomplete page from looking broken.

**Independent Test**: Open the page while its saved information is still being retrieved and confirm a loading state is shown until that information is ready.

**Acceptance Scenarios**:

1. **Given** the page has started and saved information is not yet available, **When** the user views the page, **Then** a loading state is shown.
2. **Given** a loading state is shown, **When** the saved information arrives, **Then** the loading state is replaced by the loaded content.
3. **Given** the user starts a save, upload, or checklist action, **When** that action is still in progress, **Then** the page shows that the action is in progress and does not treat it as finished.

---

### User Story 3 - Understand an empty section (Priority: P2)

When a section has nothing saved yet, the user sees an empty state that says what is missing and what the user can do next.

**Why this priority**: An empty state tells the user that nothing is saved yet and how to begin.

**Independent Test**: Open the page before a profile is saved, and again after a profile is saved with no files, and confirm each empty section explains that it has no saved items.

**Acceptance Scenarios**:

1. **Given** no profile has been saved, **When** the user opens the page, **Then** the page shows that a profile with a name is needed before files and the checklist can be used.
2. **Given** a saved profile and no termination files, **When** the user views termination files, **Then** an empty state says that no files have been uploaded yet.
3. **Given** a checklist task with no notes, **When** the user views that task's notes, **Then** the notes area shows that no note has been saved yet.
4. **Given** an empty state, **When** the user adds the missing item, **Then** the empty state is replaced by the saved item.

---

### User Story 4 - Recover from an error (Priority: P2)

When information cannot be loaded or a change cannot be saved, the user sees an error state that explains the problem and leaves the last saved information in place.

**Why this priority**: A visible error state tells the user that something failed and that earlier saved work was not lost.

**Independent Test**: Cause a load or save to fail and confirm an error state is shown and previously saved information remains.

**Acceptance Scenarios**:

1. **Given** saved information cannot be loaded, **When** the user opens the page, **Then** an error state explains that the information could not be loaded.
2. **Given** a profile, file, or checklist change cannot be saved, **When** that change fails, **Then** an error state explains the failure and the last saved information remains.
3. **Given** an error state is shown, **When** the user retries the failed action and it succeeds, **Then** the error state is cleared.

---

### Edge Cases

- What happens when the page is viewed at 375px? The profile, files, and checklist remain usable, and controls remain reachable.
- What happens when the page is viewed at 1440px? The same content and controls remain usable.
- What happens when a section is empty? The empty state explains what is missing.
- What happens when loading fails? An error state explains the failure.
- What happens when a change fails after earlier information was saved? The earlier saved information remains.
- What happens to existing checklist rules? They stay in place, including Enter to add a task, Enter to save a note, the red Remove button on newly added rows, and the done-task restrictions.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The LaidOff Helper page MUST be redesigned to follow `docs/design/DESIGN.md` and the reference images in `docs/design/`.
- **FR-002**: The redesign MUST keep all current behavior for the profile, termination files, and first-week checklist.
- **FR-003**: The page MUST show a loading state while saved information is being retrieved.
- **FR-004**: The page MUST show an empty state when a section has no saved items.
- **FR-005**: The page MUST show an error state when information cannot be loaded or a change cannot be saved.
- **FR-006**: An error state MUST NOT discard information that was already saved.
- **FR-007**: Text and controls on the redesigned page MUST meet WCAG AA contrast.
- **FR-008**: The redesigned page MUST work at viewport widths of 375px and 1440px.
- **FR-009**: Repeated controls on the redesigned page MUST reuse the same shared controls.
- **FR-010**: Existing saved profile, file, and checklist information MUST remain after the redesign.
- **FR-011**: The checklist MUST still save a note when the user presses Enter, and the note entry MUST keep its white background and green border.
- **FR-012**: The existing red Remove button MUST remain on newly added checklist rows.

### Key Entities

- **Profile**: The user's saved personal information.
- **Termination File**: A file the user uploaded for termination paperwork.
- **Checklist Task**: One first-week task, including its status, last-changed date, and notes.
- **Page State**: The condition of the page or a section: loading, empty, ready, or error.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of previously available profile, file, and checklist actions still complete successfully after the redesign.
- **SC-002**: 100% of loading, empty, and error conditions covered by this feature show the matching state.
- **SC-003**: The page is usable at both 375px and 1440px in 100% of reviewed views.
- **SC-004**: 100% of text and controls on the redesigned page meet WCAG AA contrast.
- **SC-005**: A user can find the profile, termination files, and checklist on the redesigned page in under 10 seconds.

## Assumptions

- `docs/design/DESIGN.md` is currently empty. The reference images in `docs/design/` are the visual direction for this redesign: a light page, white panels, subtle borders, and a clean checklist table.
- "The page" means the whole LaidOff Helper page, including profile, termination files, and the first-week checklist.
- Existing behavior remains, including the profile requirement before files and the checklist, Enter to add a task, Enter to save a note, and the existing checklist restrictions.
- Shared controls such as buttons, text entries, and messages are reused across the page.
- No new user actions are added.
