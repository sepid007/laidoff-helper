# Feature Specification: Daily Journal Entries

**Feature Branch**: `007-daily-journal-entries`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "Daily journal entries in the Journals section.

- Each calendar day has its own entry, based on the user's local date.
- Opening Journals on a new day shows today's date and a blank entry.
- Opening it again on the same day shows what I already wrote, and I can
  keep editing it.
- Starting a new day never deletes earlier entries. They are saved, and
  I can open them from a list of past dates.
- Writing is saved when the user clicks Save journal.
- If the page is open past midnight, keep my current text under the day
  I started it. Show the new day's blank entry the next time I open
  Journals.
- Existing journal text must be kept and assigned to a date.

-Users should be able to update or delete previous entries.

-Users should not be allowed to write for future dates but can add for previous days"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Write one entry for each day (Priority: P1)

The user opens Journals and writes in the entry for the current local calendar day. Each calendar day has its own entry. When the user comes back later on the same day, the text already written for that day is still there and can be edited. When a new day begins, the earlier entries stay saved and the new day starts blank.

**Why this priority**: A private daily journal is useful only if each day keeps its own writing and earlier days are not lost.

**Independent Test**: Write an entry today, leave and return on the same day, then open Journals on the next local day. Today's entry is kept, and the next day starts blank.

**Acceptance Scenarios**:

1. **Given** Journals is unlocked and today has no entry, **When** the user opens Journals, **Then** the entry shows today's local date and a blank entry.
2. **Given** the user has written today's entry, **When** the user opens Journals again on the same local day, **Then** that same text is shown and the user can keep editing it.
3. **Given** earlier entries exist, **When** a new local day begins, **Then** those earlier entries remain saved.
4. **Given** the user is writing, **When** the user clicks Save journal, **Then** the latest writing is saved. Typing alone does not save the entry.
5. **Given** Journals has been open since before midnight and the local date changes, **When** the user continues writing, **Then** the current text stays under the day on which that entry was started.
6. **Given** the page stayed open past midnight, **When** the user next opens Journals by returning to Journals from another section, reloading the page, or opening the page again, **Then** Journals shows the new day's entry, which is blank if that day has no saved entry.
7. **Given** the previous day's entry is still open after midnight, **When** the user chooses to leave that previous day's view, **Then** Journals moves on to the new day and the previous day's saved entry is kept.
8. **Given** a new day has begun, **When** the user opens an earlier journal, **Then** the user can add to that earlier journal.

---

### User Story 2 - Revisit, update, and delete earlier entries (Priority: P1)

The user can open earlier entries from a list of past dates. The user can change an earlier entry or delete it. The user can also add an entry for a previous day that does not yet have one.

**Why this priority**: Earlier days remain useful after the day has passed, and the user needs to correct or remove what was written.

**Independent Test**: Open a past date from the list, change its text, confirm the change is kept, then delete that entry and confirm it is gone while other days remain.

**Acceptance Scenarios**:

1. **Given** saved earlier entries, **When** the user opens Journals, **Then** a list of past dates is available and choosing one opens that day's entry.
2. **Given** an earlier entry is open, **When** the user changes its text and clicks Save journal, **Then** the change is saved for that same date.
3. **Given** today's entry or an earlier entry, **When** the user deletes it and confirms, **Then** that entry is removed and other entries stay saved.
4. **Given** today's entry or an earlier entry, **When** the user deletes it and does not confirm, **Then** that entry stays saved.
5. **Given** a previous day with no entry, **When** the user chooses that day and writes, **Then** a new entry is saved for that previous day.
6. **Given** the user tries to write for a future date, **When** that date is chosen, **Then** the user is not allowed to write or save an entry for that future date.

---

### User Story 3 - Keep existing journal text (Priority: P1)

Journal text that already exists is kept and belongs to a calendar date.

**Why this priority**: Existing private writing must not be lost when daily entries become the way Journals works.

**Independent Test**: Have existing journal text before this change, open Journals afterward, and confirm that text is still present under its assigned date.

**Acceptance Scenarios**:

1. **Given** existing journal text already belongs to a date, **When** this feature is available, **Then** that text remains under that same date.
2. **Given** existing journal text has no date, **When** this feature is available, **Then** that text is kept and assigned to the local date on which it was last saved.

---

### Edge Cases

- What happens when the user clears all text from an entry and clicks Save journal? Clearing all text and saving deletes that day's entry.
- What happens when a save fails? The user is told the entry was not saved, and the text remains in the entry so it can be saved again.
- What happens when an entry goes over 1,000 words? The existing daily limit still applies, and the extra words are not saved.
- What happens when the user's local timezone changes? Existing entries stay on the dates already assigned to them. Later entries use the user's current local date.
- What happens if an existing entry is already assigned to a future date? That existing text is kept. New writing for a future date is not allowed.
- What happens when journals are locked? Saved journal text stays hidden until the journal password unlocks it.
- What happens when the user skips a day? No entry is required for that day, and later days can still have entries.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Each calendar day MUST have its own journal entry, based on the user's local date.
- **FR-002**: Opening Journals on a new day MUST show today's local date and a blank entry when today has no saved entry.
- **FR-003**: Opening Journals again on the same local day MUST show the text already written for that day, and the user MUST be able to keep editing it.
- **FR-004**: Starting a new day MUST NOT delete earlier entries.
- **FR-005**: Earlier entries MUST remain saved and MUST be openable from a list of past dates.
- **FR-006**: Writing MUST be saved only when the user clicks Save journal. Typing alone MUST NOT save the entry.
- **FR-007**: If the page stays open past midnight, the current text MUST stay under the day on which that entry was started.
- **FR-008**: The next time Journals is opened after midnight, Journals MUST show the new day's blank entry when that day has no saved entry. Opening Journals includes returning to Journals from another section, reloading the page, and opening the page again.
- **FR-009**: Existing journal text MUST be kept and assigned to a calendar date.
- **FR-010**: Users MUST be able to update previous entries.
- **FR-011**: Users MUST be able to delete today's entry and previous entries. Deleting an entry MUST ask for confirmation, and canceling that confirmation MUST keep the entry.
- **FR-012**: Users MUST be able to add an entry for a previous day.
- **FR-013**: Users MUST NOT be allowed to write for future dates.
- **FR-014**: Each day's journal MUST remain limited to 1,000 words.
- **FR-015**: Journals MUST remain password protected.
- **FR-016**: If a save fails, the user MUST be told that the entry was not saved, and the unsaved text MUST remain available to save again.
- **FR-017**: If the user clears all text from an entry and clicks Save journal, that day's entry MUST be deleted.
- **FR-018**: Each nav link shows only its own section.
- **FR-019**: If the previous day's entry is still open after midnight, the user MUST be able to leave that previous day's view and move on to the new day without deleting the previous day's entry.
- **FR-020**: After a new day begins, the user MUST still be able to go back and add to earlier journals.

### Key Entities

- **Journal Entry**: The user's private writing for one local calendar day. It has a date and the text written for that day. One entry belongs to one calendar day.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of entries written on a local calendar day are still available when that same day is opened again.
- **SC-002**: 100% of earlier entries remain after a new day begins.
- **SC-003**: 100% of saves made with Save journal keep the latest journal text.
- **SC-004**: 100% of attempts to write for a future date are refused.
- **SC-005**: A user can open a past entry, update it, and delete it in under 30 seconds.
- **SC-006**: 100% of existing journal text remains after this feature is available.

## Assumptions

- The user's local date is the calendar date on the device the user is using.
- Existing journal text that already has a date keeps that date.
- The list of past dates shows days that already have saved entries, newest first.
- A previous day with no saved entry can be chosen so the user can add an entry for that day.
- The existing 1,000-word limit and journal password protection remain.
- Journals remain unavailable until a named profile has been saved.
- After midnight, returning to Journals from another section, reloading the page, or opening the page again counts as opening Journals again.
- Leaving the previous day's view after midnight does not delete that previous day's entry.
