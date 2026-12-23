# Feature Specification: Layoff First Week

**Feature Branch**: `001-layoff-first-week`

**Created**: 2026-12-22

**Status**: Draft

**Input**: User description: "A user upload a profile about himself/herself. User can upload files that had to be signed upon termination and can create a list of things that needs to be done with in the first week of termination. There should be a list of things by default like creating an account in EDD, sign the paperworks, start creating a new resume, and user should be able to add to the list and then click on them and move them to the done status."

## Clarifications

### Session 2026-12-22

- Q: After a termination file is uploaded, should the user be able to delete it from the helper? → A: Yes. The user can delete an uploaded file, and it disappears from the list and storage.
- Q: Must the user save a profile before they can upload termination files or use the first-week checklist? → A: Yes. The user must save a profile with a name before files or the checklist become available.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Save a personal profile (Priority: P1)

A person who was just laid off opens LaidOff Helper and records a profile about themselves so the rest of their first-week work has a clear owner and context. They can enter who they are and the layoff details they want to keep, and they can return later to review or update that profile.

**Why this priority**: The profile is the starting point for the helper. Without it, uploaded papers and first-week tasks are not tied to a person.

**Independent Test**: Can be fully tested by creating a profile, leaving the helper, returning, and confirming the same profile details are shown.

**Acceptance Scenarios**:

1. **Given** no profile exists yet, **When** the user saves a profile with their name, **Then** the helper stores that profile and shows it back to the user.
2. **Given** a saved profile, **When** the user updates a profile detail and saves again, **Then** the helper shows the updated detail.
3. **Given** a saved profile, **When** the user leaves and later reopens the helper, **Then** the previously saved profile is still available.
4. **Given** the user is creating a profile, **When** they also enter last employer, last day of work, contact information, and notes, **Then** those details are saved with the profile and shown when the profile is viewed.

---

### User Story 2 - Upload termination paperwork (Priority: P2)

The user uploads files they had to sign, or were given, at termination, such as a separation agreement or related notices. They can see the uploaded files later, open them when they need to review what they signed, and delete a file they no longer want stored.

**Why this priority**: Signed termination papers are easy to lose and are often needed during the first week, including when completing the "sign the paperwork" task.

**Independent Test**: Can be fully tested after a profile with a name is saved, by uploading a termination document, confirming it appears in the user's file list, and retrieving the same file after reopening the helper.

**Acceptance Scenarios**:

1. **Given** the user has saved a profile with a name, **When** they upload a termination file, **Then** the helper stores the file and lists it with its original name.
2. **Given** one or more uploaded termination files, **When** the user opens a listed file, **Then** they can view or retrieve that same file.
3. **Given** uploaded termination files, **When** the user leaves and later reopens the helper, **Then** the previously uploaded files are still listed and retrievable.
4. **Given** the user selects a PDF, common image, or common word-processing termination file, **When** they upload it, **Then** the helper accepts the file.
5. **Given** the user selects an empty, unreadable, or unsupported file, **When** they try to upload it, **Then** the helper rejects the upload and explains that the file could not be added.
6. **Given** the user has saved a profile and uploaded termination files, **When** they use the helper, **Then** those records are shown only in that user's own helper workspace.
7. **Given** an uploaded termination file, **When** the user deletes that file, **Then** it disappears from the file list and can no longer be retrieved.

---

### User Story 3 - Work the first-week checklist (Priority: P3)

The user sees a first-week task list that already includes default items: create an EDD account, sign the paperwork, and start creating a new resume. They can add their own tasks, select a task, and move it to done.

**Why this priority**: The first week after termination is time-sensitive. A ready-made list plus the ability to add and complete tasks is the core day-to-day value of the helper.

**Independent Test**: Can be fully tested after a profile with a name is saved, by opening a new first-week list, confirming the three default tasks, adding a custom task, marking a task done, and confirming those states persist.

**Acceptance Scenarios**:

1. **Given** the user has saved a profile with a name and has not customized the first-week list, **When** they open the list, **Then** they see these default tasks as not done: create an EDD account, sign the paperwork, and start creating a new resume.
2. **Given** the first-week list, **When** the user adds a new task with a name, **Then** the new task appears on the list as not done.
3. **Given** a not-done task, **When** the user selects that task to complete it, **Then** the task moves to done status and is visibly distinct from not-done tasks.
4. **Given** added tasks and completed tasks, **When** the user leaves and later reopens the helper, **Then** the same tasks and done statuses are still shown.
5. **Given** a done task, **When** the user chooses to undo completion, **Then** the task returns to not-done status.
6. **Given** a custom task and the default tasks, **When** the user removes the custom task, **Then** the custom task disappears and the default tasks remain.
7. **Given** the first-week list, **When** the user tries to add a task with a blank name, **Then** the helper rejects the add and asks for a task name.

---

### Edge Cases

- What happens when the user tries to save a profile with no name? The helper rejects the save and tells the user that a name is required.
- What happens when the user uploads an empty file, an unreadable file, or a file type the helper does not accept? The helper rejects the upload and explains that the file could not be added.
- What happens when the user uploads a file with the same name as an existing file? The helper keeps both files distinguishable so the earlier file is not silently replaced.
- What happens when the user tries to add a checklist item with a blank or whitespace-only name? The helper rejects the add and asks for a task name.
- What happens when the user adds a task whose name matches an existing task? The helper allows the new task and keeps each item separately completable.
- What happens when the user selects a task that is already done? The helper keeps it done and does not create a duplicate.
- What happens when the user wants to undo a mistaken completion? The helper lets the user move a done task back to not done.
- What happens when the user removes a custom task? The helper removes that custom task only. Default tasks remain on the list and can still be marked done.
- What happens when no termination files have been uploaded yet? The helper shows an empty file list and still allows uploads.
- What happens when the user deletes an uploaded termination file? The helper removes it from the list and storage, and later retrieval of that file fails.
- What happens when the user tries to upload a termination file or open the first-week checklist before saving a profile with a name? The helper blocks those actions and asks the user to save a profile first.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Users MUST be able to create and save a personal profile about themselves.
- **FR-002**: A profile MUST include the user's name. Users MUST also be able to record last employer, last day of work, contact information, and free-text notes.
- **FR-003**: Users MUST be able to view and update their saved profile.
- **FR-004**: System MUST keep the saved profile available after the user leaves and later returns.
- **FR-005**: Users MUST be able to upload one or more files related to paperwork they had to sign or received upon termination.
- **FR-006**: System MUST list uploaded termination files by original file name and MUST let the user retrieve a previously uploaded file.
- **FR-007**: System MUST accept common document and image files used for termination paperwork, including PDF, common image files, and common word-processing files.
- **FR-008**: System MUST reject profile saves that omit a name, and MUST reject uploads that are empty, unreadable, or of an unsupported type, with a clear message to the user.
- **FR-009**: System MUST present a first-week termination checklist.
- **FR-010**: A new first-week checklist MUST include these default tasks, each starting as not done: create an EDD account, sign the paperwork, and start creating a new resume.
- **FR-011**: Users MUST be able to add a custom task to the first-week checklist by providing a task name.
- **FR-012**: Users MUST be able to select a checklist task and move it to done status.
- **FR-013**: System MUST show done tasks as distinct from not-done tasks.
- **FR-014**: Users MUST be able to move a done task back to not done.
- **FR-015**: Users MUST be able to remove a custom task. Default tasks MUST remain available on the checklist.
- **FR-016**: System MUST keep the checklist, including custom tasks and done statuses, available after the user leaves and later returns.
- **FR-017**: System MUST keep one user's profile, termination files, and checklist private to that user.
- **FR-018**: System MUST reject a new checklist task that has no usable name.
- **FR-019**: Users MUST be able to delete an uploaded termination file. After deletion, the file MUST disappear from the list and MUST no longer be retrievable.
- **FR-020**: System MUST require a saved profile with a name before the user can upload termination files or use the first-week checklist.

### Key Entities

- **Profile**: The user's personal record. Includes name and optional layoff context such as last employer, last day of work, contact information, and notes.
- **Termination File**: A document or image the user uploaded because it relates to paperwork signed or received at termination. Includes original file name and the stored file content.
- **Checklist**: The user's first-week task list after termination.
- **Checklist Task**: One item on the checklist. Has a name, a done or not-done status, and an origin of either default or custom.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A new user can create and save a profile in under 3 minutes.
- **SC-002**: A user can upload a termination file and see it in their file list in under 1 minute.
- **SC-003**: 100% of new first-week checklists show the three default tasks before the user adds anything.
- **SC-004**: A user can add a custom task and mark any task done in under 30 seconds per action.
- **SC-005**: After leaving and returning, the user sees the same profile, uploaded files, and checklist statuses in 100% of successful save cases.
- **SC-006**: 90% of first-time users can save a profile, upload one termination file, and mark one default task done on the first attempt without assistance.

## Assumptions

- The helper is used by one person managing their own layoff, not by an employer or a multi-person team.
- A saved profile with a name is required before termination files or the first-week checklist can be used.
- "Upload a profile" means the user provides and saves personal profile details. An optional profile document attachment is not required for the first version.
- EDD means the California Employment Development Department, as named in the request.
- The first-week list is a personal tracker. The helper does not create the EDD account, sign documents, or write the resume for the user.
- Common termination paperwork arrives as PDF, image, or word-processing files.
- Users can correct mistakes by editing the profile, uploading additional files, deleting uploaded files, adding tasks, removing custom tasks, and moving tasks between done and not done.
- Profile details, uploaded files, and checklist state remain available between sessions.
- Creating employer accounts, submitting unemployment claims, providing legal advice, and electronic signature capture are out of scope.
- The helper runs as a private local tool for the laid-off person.
