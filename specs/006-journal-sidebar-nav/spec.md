# Feature Specification: Journal Sidebar Navigation

**Feature Branch**: `006-journal-sidebar-nav`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "I want to keep the pages clean and clear. Not many components on the page. I want the profile to be like a sidebar and I can hide it on the page. also termination files can be become smaller so it doesn't take much space on the page. First week checklist won't be much important after the first week is done an we are done with those tasks. They should be on the page and user should be able to change it whenever they want and nothing should stop them. I want to add new sections to this app such as journals so users can add up to 1000 words of journaling each day. It's okay if they don't use the journaling section everyday . I want that part to be password protected so if they don't want anybody to see what they wrote in their journals it's protected.  I want to have a nav bar on the page so user can navigate to different sections of the page easily."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Move around a clean page (Priority: P1)

The user opens LaidOff Helper and sees a clean, uncluttered page. A navigation bar lets the user move to the profile, termination files, first-week checklist, and journals. The profile is a sidebar the user can hide. Termination files take less space than they do now.

**Why this priority**: A clear page and a navigation bar let the user reach the section they need without crowding the page.

**Independent Test**: Open the page, use the navigation bar to reach each section, hide and show the profile sidebar, and confirm termination files take less space than before.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user opens it, **Then** a navigation bar is shown and the page stays clean and uncluttered.
2. **Given** the navigation bar, **When** the user chooses Profile, Termination files, First-week checklist, or Journals, **Then** each nav link shows only its own section.
3. **Given** the profile sidebar is shown, **When** the user hides it, **Then** the profile sidebar is hidden and the user can show it again.
4. **Given** termination files, **When** the user views the page, **Then** that section takes less space than it did before this change.

---

### User Story 2 - Keep the first-week checklist available (Priority: P1)

The first-week checklist remains on the page after the first week. The user can still change those tasks whenever they want.

**Why this priority**: The checklist should remain usable after the first week instead of disappearing.

**Independent Test**: Open the checklist after the first week and change a task.

**Acceptance Scenarios**:

1. **Given** the first week has passed, **When** the user opens the page, **Then** the first-week checklist is still on the page.
2. **Given** a checklist task, **When** the user wants to change it after the first week, **Then** the checklist remains available and the existing checklist rules still apply.

---

### User Story 3 - Write a private daily journal (Priority: P1)

The user can write a journal for a day. A day's journal can contain up to 1,000 words. The user does not have to write a journal every day. Journals are password protected so another person cannot read them without the password.

**Why this priority**: Journals give the user a private place to record what happened that day.

**Independent Test**: Unlock journals with the password, write a journal for today, lock journals, and confirm the journal cannot be read until the password is entered again.

**Acceptance Scenarios**:

1. **Given** journals are locked, **When** the user opens Journals, **Then** the saved journal text is not shown and the user is asked for the journal password.
2. **Given** journals are locked, **When** the user enters the correct password, **Then** the user can read and write journals.
3. **Given** journals are locked, **When** the user enters an incorrect password, **Then** the saved journal text stays hidden.
4. **Given** journals are unlocked, **When** the user writes up to 1,000 words for a day and saves, **Then** that day's journal is saved.
5. **Given** a day's journal already has 1,000 words, **When** the user tries to save more than 1,000 words for that day, **Then** the extra words are not saved and the user is told the daily limit.
6. **Given** the user skips a day, **When** the user later opens Journals, **Then** the missed day does not block later journals.
7. **Given** journals are unlocked, **When** the user locks journals, **Then** the saved journal text is hidden again.
8. **Given** the user has forgotten the journal password, **When** the user tries to open Journals, **Then** saved journals stay locked. The user may erase the journals and set a new password, and the erased journals cannot be recovered.

---

### Edge Cases

- What happens when the profile sidebar is hidden? The navigation bar can show the profile again.
- What happens when a journal is empty? No journal is saved for that day.
- What happens when a journal is longer than 1,000 words? The user is told the daily limit and the extra words are not saved.
- What happens when the user does not journal on a day? Later days can still have journals.
- What happens when journals are locked? Saved journal text is not shown.
- What happens when no profile with a name has been saved? Files, the checklist, and journals stay unavailable until the user saves a profile with a name.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The page MUST stay clean and clear, with few controls visible at once.
- **FR-002**: The page MUST have a navigation bar that moves the user to Profile, Termination files, First-week checklist, and Journals. each nav link shows only its own section.
- **FR-003**: The profile MUST appear as a sidebar.
- **FR-004**: Users MUST be able to hide and show the profile sidebar.
- **FR-005**: Termination files MUST take less space on the page than before this change.
- **FR-006**: The first-week checklist MUST remain on the page after the first week.
- **FR-007**: Users MUST be able to change the first-week checklist after the first week. Existing checklist restrictions, including the done-task restrictions, MUST remain.
- **FR-008**: The page MUST include a Journals section.
- **FR-009**: Users MUST be able to save up to 1,000 words of journaling for each day.
- **FR-010**: The system MUST NOT require a journal on every day.
- **FR-011**: Journals MUST be password protected so saved journal text is not shown without the journal password.
- **FR-012**: An incorrect journal password MUST NOT reveal saved journal text.
- **FR-013**: Users MUST be able to lock journals again after unlocking them.
- **FR-014**: If the journal password is forgotten, saved journals MUST stay locked. The user MAY erase the journals and set a new password. Erased journals MUST NOT be recoverable.
- **FR-015**: Existing saved profile, file, and checklist information MUST remain.
- **FR-016**: The redesigned page MUST keep loading, empty, and error states.

### Key Entities

- **Profile**: The user's saved personal information, shown in a sidebar that can be hidden.
- **Termination File**: A file the user uploaded for termination paperwork.
- **Checklist Task**: One first-week task.
- **Journal**: The user's private writing for one day, limited to 1,000 words and protected by a journal password.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can reach Profile, Termination files, First-week checklist, and Journals from the navigation bar in under 10 seconds.
- **SC-002**: 100% of attempts to hide the profile sidebar hide it, and 100% of attempts to show it again show it.
- **SC-003**: Termination files occupy less of the page than before this change.
- **SC-004**: 100% of saved journals remain unread until the correct journal password is entered.
- **SC-005**: A user can save a day's journal of up to 1,000 words, and 100% of attempts to save more than 1,000 words for that day are refused.

## Assumptions

- Journals is the new section. No other new section is added.
- One journal is kept for each calendar day.
- The user sets the journal password the first time journals are used.
- The journal password is not stored as readable text.
- After the first week, the checklist stays on the page and keeps its existing rules.
- A forgotten journal password cannot be used to recover saved journals. The user can erase journals and set a new password.
- Existing profile, file, and checklist information remains.
- The page remains usable at 375px and 1440px, and text and controls meet WCAG AA contrast.
