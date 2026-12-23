# Feature Specification: Checklist Row Controls

**Feature Branch**: `003-checklist-row-controls`

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "I want each newly added row in the datatable to have a remove button. The button should be red. When the status is done it should not allow to change it to in progress.The message should show on top and in a color that is visible. When the status is done it should not be allowed to Remove. I want to add a new column to the datatable that shows the date that data was changed and a column for notes.In notes user should be able to add some notes and it appends to the perivious note."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Remove a newly added row (Priority: P1)

The user adds a task to the first-week checklist datatable. That newly added row has a red Remove button so the user can delete a task they no longer need.

**Why this priority**: A visible remove action on every newly added row lets the user clean up tasks they created.

**Independent Test**: Add a task to the datatable and confirm that row shows a red Remove button, then use it on a task that is not done and confirm the row disappears.

**Acceptance Scenarios**:

1. **Given** the checklist datatable, **When** the user adds a new task, **Then** that new row shows a red Remove button.
2. **Given** a newly added row whose status is not done, **When** the user chooses Remove, **Then** that row is removed from the datatable.
3. **Given** the three default tasks, **When** the user views the datatable, **Then** those default rows do not show a Remove button.

---

### User Story 2 - Protect a done task (Priority: P1)

When a task is done, the user cannot move it back to in progress and cannot remove it. If the user tries either action, the helper explains the restriction in a message at the top of the checklist, in a color that is easy to see.

**Why this priority**: A finished task should stay finished. Blocking these changes prevents accidental loss of completed work.

**Independent Test**: Mark a newly added task done, try to set it to in progress, and try to remove it. Confirm the task stays done, remains in the datatable, and a visible message appears at the top of the checklist.

**Acceptance Scenarios**:

1. **Given** a task whose status is done, **When** the user tries to change that status to in progress, **Then** the status remains done and a message explains that a done task cannot be changed to in progress.
2. **Given** a newly added task whose status is done, **When** the user tries to remove it, **Then** the row stays in the datatable and a message explains that a done task cannot be removed.
3. **Given** either blocked action, **When** the helper shows the restriction message, **Then** that message appears at the top of the checklist section and uses a color that stands out from the background.
4. **Given** a task whose status is done, **When** the user changes that status to not started, **Then** the status becomes not started.
5. **Given** a task that was done and is now not started, **When** the user removes that newly added task, **Then** the row is removed.

---

### User Story 3 - See when a row last changed (Priority: P2)

The datatable includes a column that shows the date each task was last changed, so the user can tell how recently that row was updated.

**Why this priority**: The last-changed date helps the user see which tasks have recent activity.

**Independent Test**: Add a task, change its status, and confirm the row shows the date of that latest saved change.

**Acceptance Scenarios**:

1. **Given** the checklist datatable, **When** the user views it, **Then** each task row shows a last-changed date column.
2. **Given** a newly added task, **When** it appears in the datatable, **Then** its last-changed date is the date it was added.
3. **Given** an existing task, **When** the user saves a status change or adds a note, **Then** that row's last-changed date becomes the date of that saved change.
4. **Given** a saved last-changed date, **When** the user leaves and later reopens the helper, **Then** the same date is shown.

---

### User Story 4 - Append notes to a task (Priority: P2)

The datatable includes a notes column. The user can add a note to a task. Each new note is appended after the notes already saved for that task.

**Why this priority**: Notes keep task-specific reminders with the task, and appending preserves earlier notes.

**Independent Test**: Add one note to a task, add a second note, and confirm both notes remain on that row in the order they were added.

**Acceptance Scenarios**:

1. **Given** the checklist datatable, **When** the user views it, **Then** each task row has a notes column.
2. **Given** a task with no notes, **When** the user adds a note, **Then** that note is shown on the row.
3. **Given** a task that already has notes, **When** the user adds another note, **Then** the new note is appended after the previous notes and the earlier notes remain.
4. **Given** saved notes, **When** the user leaves and later reopens the helper, **Then** the same notes are shown in the same order.
5. **Given** the notes entry is empty or only spaces, **When** the user tries to add it, **Then** no note is added.

---

### Edge Cases

- What happens when a done task is offered the in progress status? The helper refuses that change, keeps the task done, and shows the restriction message at the top of the checklist.
- What happens when the user tries to remove a done task? The helper refuses the removal, keeps the row, and shows the restriction message at the top of the checklist.
- What happens when a done task is changed to not started? The helper allows that change.
- What happens when a note is blank or only spaces? The helper does not append it and asks for note text.
- What happens when a note has leading or trailing spaces? The helper stores the note without those surrounding spaces.
- What happens when saving a note, status change, or removal fails? The helper keeps the last saved row and tells the user the change was not saved.
- What happens to tasks saved before this feature? Those tasks remain, show a last-changed date based on their existing saved history, and start with no notes.
- What happens when no profile with a name has been saved? The checklist datatable stays unavailable until the user saves a profile with a name.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Every newly added row in the checklist datatable MUST have a Remove button.
- **FR-002**: The Remove button MUST be red.
- **FR-003**: Default task rows MUST NOT have a Remove button.
- **FR-004**: When a task's status is done, the system MUST NOT allow that status to be changed to in progress.
- **FR-005**: When a task's status is done, the system MUST NOT allow that task to be removed.
- **FR-006**: When a done-task restriction blocks a status change or a removal, the system MUST show an explanatory message at the top of the checklist section.
- **FR-007**: The restriction message MUST use a color that is clearly visible against the page background.
- **FR-008**: Users MUST still be able to change a done task to not started.
- **FR-009**: The datatable MUST include a column that shows the date each task row was last changed.
- **FR-010**: The last-changed date MUST be updated when a task is added, when its status is saved, and when a note is appended.
- **FR-011**: The datatable MUST include a notes column for each task row.
- **FR-012**: Users MUST be able to add a note to a task from that task's row.
- **FR-013**: A newly added note MUST be appended after any notes already saved for that task, without replacing earlier notes.
- **FR-014**: The system MUST reject a blank or whitespace-only note.
- **FR-015**: The system MUST keep last-changed dates and appended notes after the user leaves and later returns.
- **FR-016**: Existing checklist tasks MUST remain and MUST appear with the new columns.
- **FR-017**: If a requested change cannot be saved, the system MUST keep the last saved row and MUST tell the user the change was not saved.

### Key Entities

- **Checklist Task**: One row in the first-week datatable. In addition to its name, status, and origin, it has a last-changed date and a list of notes.
- **Task Note**: One note saved on a checklist task. Notes stay in the order they were added.
- **Restriction Message**: The notice shown when a done task cannot be moved to in progress or cannot be removed.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of newly added rows show a red Remove button.
- **SC-002**: 100% of attempts to change a done task to in progress leave that task done.
- **SC-003**: 100% of attempts to remove a done task leave that row in the datatable.
- **SC-004**: Restriction messages appear at the top of the checklist section in 100% of blocked attempts, and users can read them without changing the page.
- **SC-005**: 100% of task rows show a last-changed date.
- **SC-006**: A user can append a note to a task in under 20 seconds.
- **SC-007**: After two notes are added to one task, both notes remain in the order added in 100% of successful saves.
- **SC-008**: After leaving and returning, 100% of successfully saved notes and last-changed dates are shown unchanged.

## Assumptions

- "Newly added row" means a custom task the user created. The three default tasks continue to have no Remove button.
- A done task may still be changed to not started. Only the change from done to in progress is blocked.
- The restriction message is shown at the top of the checklist section, above the datatable.
- The last-changed column shows the calendar date of the most recent saved change to that row.
- Notes are added from the notes cell of the task row. Appended notes are shown as separate entries in the order added.
- Notes can be added regardless of the task's status.
- Existing checklist behavior for adding tasks, the three statuses, and the profile requirement continues except where this feature changes it.
- Profile and termination-file behavior are unchanged.
