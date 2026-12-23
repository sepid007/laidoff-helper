# Feature Specification: Note Enter Save

**Feature Branch**: `004-note-enter-save`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "please do not do the undo button. only remove the Add note button and let the user to save the note by hitting enter. Also Change the color of the Add note to Green"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Save a note with Enter (Priority: P1)

The user writes a note on a checklist row and presses Enter to save it. The notes area no longer shows an Add note button. The note entry that remains has a white background and a green border. The saved note is appended after any notes already on that row.

**Why this priority**: Saving a note with Enter matches the way a new task is added, and the note entry has a white background with a green border.

**Independent Test**: Open the checklist, confirm no Add note button is shown and the note entry has a white background, type a note on a row, press Enter, and confirm the note is appended to that row.

**Acceptance Scenarios**:

1. **Given** a checklist task row, **When** the user views the notes area, **Then** the note entry is available and no Add note button is shown.
2. **Given** a checklist task row, **When** the user views the notes area, **Then** the note entry has a white background and a green border.
3. **Given** the user has written a note on a task row, **When** the user presses Enter, **Then** that note is saved and appended after any earlier notes on that row.
4. **Given** a note was saved with Enter, **When** the save succeeds, **Then** the note entry for that row is cleared so the user can write another note.
5. **Given** the note entry is empty or only spaces, **When** the user presses Enter, **Then** no note is added.
6. **Given** a note saved with Enter, **When** the user leaves and later reopens the helper, **Then** that note is still shown on the same row.

---

### Edge Cases

- What happens when the note entry is blank or only spaces and the user presses Enter? The helper does not append a note and asks for note text.
- What happens when a note has leading or trailing spaces? The helper stores the note without those surrounding spaces.
- What happens when the user presses Enter more than once quickly while a note is being saved? The helper saves that note only once.
- What happens when saving a note fails? The helper keeps the typed note in the entry and tells the user the note was not saved.
- What happens when the note entry has a white background? The text the user types in that entry remains readable.
- What happens to the Actions column? It stays as it is. No Undo button is added.
- What happens when no profile with a name has been saved? The checklist stays unavailable until the user saves a profile with a name.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to save a note on a checklist row by pressing Enter in that row's note entry.
- **FR-002**: The checklist MUST NOT show an Add note button.
- **FR-003**: The note entry on each checklist task row MUST have a white background and a green border.
- **FR-004**: Text typed in the note entry MUST remain readable.
- **FR-005**: A note saved with Enter MUST be appended after any notes already saved for that row, without replacing earlier notes.
- **FR-006**: After a note is saved with Enter, the note entry for that row MUST be cleared.
- **FR-007**: The system MUST reject a blank or whitespace-only note submitted with Enter.
- **FR-008**: If a note cannot be saved, the system MUST keep the typed note and the last saved notes, and MUST tell the user the note was not saved.
- **FR-009**: Notes saved with Enter MUST remain after the user leaves and later returns.
- **FR-010**: The Actions column MUST NOT gain an Undo button as part of this feature.

### Key Entities

- **Checklist Task**: One row in the first-week checklist. It has a name, a status, a last-changed date, notes, and actions.
- **Task Note**: One note saved on a checklist task. Notes stay in the order they were added.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of checklist task rows let the user save a note by pressing Enter, and none of those rows show an Add note button.
- **SC-002**: 100% of checklist task rows show a note entry with a white background.
- **SC-003**: A user can write a note and save it with Enter in under 15 seconds.
- **SC-004**: After a note is saved with Enter, that note remains appended on the same row in 100% of successful saves.
- **SC-005**: After leaving and returning, 100% of notes saved with Enter are shown unchanged.

## Assumptions

- The Undo button from the earlier request is out of scope. The Actions column is unchanged.
- The note entry that remains after the Add note button is removed has a white background and a green border. Saved notes already on the row keep their current appearance.
- Enter in the note entry saves the note. The note entry stays a single-line entry, so Enter does not insert a new line.
- Existing checklist behavior continues except where this feature changes it: notes still append, the existing Remove button stays red, and a done task still cannot be deleted.
- Profile and termination-file behavior are unchanged.
