# Feature Specification: Checklist Datagrid

**Feature Branch**: `002-checklist-datagrid`

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "I would like that the first-week checklist to be a datagrid with a builtin textbox in it and when the user types in it and hits the enter it adds to the datagrid and shows the status like not started, in progress, done"

## Clarifications

### Session 2026-12-22

- Q: How should the user change a task's status among not started, in progress, and done? → A: The status on the row opens a choice of not started, in progress, and done, and the user picks one.
- Q: Where inside the datagrid should the builtin textbox for a new task appear? → A: A dedicated entry row at the top of the datagrid, above the existing tasks.
- Q: After the user presses Enter, where should the newly added task appear in the datagrid? → A: Directly below the entry row, as the first task.
- Q: Should the user be able to rename a task that is already in the datagrid? → A: Existing task names cannot be renamed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See the first-week checklist as a datagrid (Priority: P1)

A person who has saved a profile opens the first-week checklist and sees it as a datagrid. Each task is one row. The row shows the task name and the task's current status: not started, in progress, or done.

**Why this priority**: The checklist is the day-to-day view of first-week work. A grid with a visible status lets the user see at a glance what has not begun, what is underway, and what is finished.

**Independent Test**: Can be fully tested after a profile with a name is saved, by opening the checklist and confirming every existing task appears as a datagrid row with one of the three statuses.

**Acceptance Scenarios**:

1. **Given** the user has saved a profile with a name, **When** they open the first-week checklist, **Then** the checklist is shown as a datagrid with a task column and a status column.
2. **Given** a new first-week checklist, **When** the user opens it, **Then** the three default tasks appear as rows: create an EDD account, sign the paperwork, and start creating a new resume, each with the status not started.
3. **Given** tasks that were previously recorded as not done, **When** the user opens the datagrid, **Then** those tasks show the status not started.
4. **Given** tasks that were previously recorded as done, **When** the user opens the datagrid, **Then** those tasks show the status done.
5. **Given** the datagrid, **When** the user looks at any task row, **Then** that row shows exactly one status: not started, in progress, or done.

---

### User Story 2 - Add a task from the builtin textbox (Priority: P1)

The datagrid includes a dedicated entry row at the top, above the existing tasks. The user types a task name in that row's builtin textbox and presses Enter. The new task is added as a row in the datagrid.

**Why this priority**: Adding work from inside the grid keeps the checklist in one place and removes the need to leave the grid to record a new task.

**Independent Test**: Can be fully tested by typing a new task name into the datagrid's builtin textbox, pressing Enter, and confirming a new row appears with the status not started.

**Acceptance Scenarios**:

1. **Given** the checklist datagrid, **When** the user looks at it, **Then** a dedicated entry row with a textbox for a new task is at the top of the datagrid, above the existing tasks.
2. **Given** the builtin textbox contains a task name, **When** the user presses Enter, **Then** a new row with that task name is added directly below the entry row, as the first task, and its status is not started.
3. **Given** a task was just added with Enter, **When** the add succeeds, **Then** the builtin textbox is cleared and remains ready for the next task.
4. **Given** the builtin textbox is empty or contains only spaces, **When** the user presses Enter, **Then** no row is added and the helper asks for a task name.
5. **Given** a newly added task, **When** the user leaves and later reopens the helper, **Then** that task is still a row in the datagrid in the same position.

---

### User Story 3 - Change a task's status (Priority: P2)

The user updates the status of a task from that task's row. Opening the status on the row shows a choice of not started, in progress, and done, and the user picks one so the grid reflects where the work actually stands.

**Why this priority**: Showing three statuses is only useful if the user can set them. In progress is the new state between not started and done.

**Independent Test**: Can be fully tested by changing one task from not started to in progress, then to done, then back to not started, and confirming each choice is shown and kept after reopening.

**Acceptance Scenarios**:

1. **Given** a task row with status not started, **When** the user sets that row's status to in progress, **Then** the row shows in progress.
2. **Given** a task row with status in progress, **When** the user sets that row's status to done, **Then** the row shows done.
3. **Given** a task row with any of the three statuses, **When** the user opens that row's status and picks a different one of not started, in progress, or done, **Then** the row shows the chosen status.
4. **Given** tasks in different statuses, **When** the user leaves and later reopens the helper, **Then** each task still shows the status that was last saved.

---

### Edge Cases

- What happens when the user presses Enter in the builtin textbox with a blank or whitespace-only name? The helper does not add a row and tells the user that a task name is required.
- What happens when the typed name has leading or trailing spaces? The helper stores the name without those surrounding spaces.
- What happens when the new task name matches an existing task? The helper still adds a separate row, and each row keeps its own status.
- What happens when the user presses Enter more than once for the same typed name before the add finishes? The helper adds that entry only once.
- What happens when adding a task or changing a status cannot be saved? The helper keeps the previous grid contents, tells the user the change was not saved, and leaves a failed new-task entry in the builtin textbox so it can be retried.
- What happens to checklist tasks saved before this feature? Tasks previously marked not done appear as not started. Tasks previously marked done remain done. No existing task is lost.
- What happens when the user wants to remove a custom task? The user can remove a custom task from its row. Default tasks stay in the datagrid.
- What happens when no profile with a name has been saved? The checklist datagrid stays unavailable until the user saves a profile with a name.
- What happens when the user tries to use a status other than not started, in progress, or done? The helper does not accept that status.
- What happens when the user wants to change the name of a task already in the datagrid? Existing task names cannot be renamed. A mistaken custom task can be removed and added again.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST present the first-week checklist as a datagrid.
- **FR-002**: The datagrid MUST show one row per checklist task, with the task name and the task status on that row.
- **FR-003**: The datagrid MUST include a dedicated entry row at the top, above the existing tasks, with a builtin textbox for entering a new task name.
- **FR-004**: When the user types a usable task name in the builtin textbox and presses Enter, the system MUST add that task as a new datagrid row directly below the entry row, as the first task.
- **FR-005**: A newly added task MUST start with the status not started.
- **FR-006**: After a successful add, the system MUST clear the builtin textbox and leave it ready for another entry.
- **FR-007**: System MUST reject an Enter submission whose task name is blank or only whitespace, and MUST tell the user that a task name is required.
- **FR-008**: Each task row MUST show exactly one of these statuses: not started, in progress, or done.
- **FR-009**: Users MUST be able to change a task's status from that task's row. Opening the status on the row MUST offer a choice of not started, in progress, and done, and the status the user picks MUST become that task's status.
- **FR-010**: System MUST keep the three default first-week tasks in the datagrid: create an EDD account, sign the paperwork, and start creating a new resume.
- **FR-011**: System MUST preserve existing checklist tasks. Previously not-done tasks MUST appear as not started, and previously done tasks MUST appear as done.
- **FR-012**: System MUST keep datagrid tasks, their order, and their statuses available after the user leaves and later returns.
- **FR-013**: Users MUST be able to remove a custom task from the datagrid. Default tasks MUST remain in the datagrid.
- **FR-014**: System MUST require a saved profile with a name before the checklist datagrid can be used.
- **FR-015**: If a new task or a status change cannot be saved, the system MUST leave the last saved grid state unchanged and MUST tell the user the change was not saved.
- **FR-016**: System MUST use the builtin textbox as the way to add a checklist task, in place of a separate add-task form outside the datagrid.
- **FR-017**: System MUST NOT allow the user to rename a task that is already in the datagrid.

### Key Entities

- **Checklist Datagrid**: The table-like view of the user's first-week checklist. It contains a dedicated entry row at the top, above the task rows, with a builtin textbox for adding a task.
- **Checklist Task**: One row in the datagrid. Has a name, a status of not started, in progress, or done, and an origin of either default or custom.
- **New-task entry**: The text the user is typing in the datagrid's builtin textbox before pressing Enter.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of checklist tasks are shown as datagrid rows, and each row shows one of the three statuses.
- **SC-002**: A user can add a task by typing in the builtin textbox and pressing Enter in under 15 seconds.
- **SC-003**: A user can change a task from not started to in progress, and from in progress to done, in under 10 seconds per change.
- **SC-004**: After leaving and returning, 100% of successfully saved tasks and statuses are shown unchanged.
- **SC-005**: 100% of tasks that existed before this change remain present, with earlier not-done tasks shown as not started and earlier done tasks shown as done.
- **SC-006**: 90% of first-time users can add one task with Enter and set one task to in progress on the first attempt without assistance.

## Assumptions

- The datagrid is a simple table-like grid. It does not need sorting, filtering, paging, or column resizing for this feature.
- The builtin textbox sits in the dedicated entry row at the top of the datagrid and is used only to create a new task.
- Opening the status on a row shows the three status choices. Clicking the task name does not change the status.
- The user may move a task directly between any of the three statuses. There is no required order.
- The earlier two-state checklist behavior is replaced by these three statuses. The earlier rule that selecting an already-done task leaves it done is replaced by direct status selection.
- The profile requirement, default tasks, duplicate-name allowance, and custom-task removal from the existing first-week checklist continue to apply.
- Profile and termination-file behavior are unchanged.
- The helper remains a private local tool for one person managing their own layoff.
