# Feature Specification: Calendar Email Reminders

**Feature Branch**: `009-calendar-reminders`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "Built-in calendar with email reminders.

- Add \"Calendar\" to the nav bar. It shows only its own section.
- Month, week and list views.
- Create, edit and delete events. Types: Reminder, Call, Interview, Other.
- All types: title, date, time, time zone and notes.
- Call: also contact name and phone number or link.
- Interview: also company, role, interviewer, and location or link.
- Each event can have one or more email reminders: at the time, 15
  minutes, 1 hour or 1 day before. Default: 1 hour before.
- Reminders go only to the user's own verified email address.
- The email shows the title, time with time zone, and a link to the
  event. Leave private notes out.
- Reminders are sent even when the app is closed.
- Editing an event reschedules its reminders. Deleting cancels them.
- Never send the same reminder twice. Retry if sending fails, and show
  failed reminders in the app.
- If a reminder is missed, send it late only if the event hasn't started.
- Include a \"Send test email\" button.
- Follow docs/design/DESIGN.md.

Not included: Google sync, repeating events, inviting other people."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Keep events on a calendar (Priority: P1)

The user opens Calendar from the nav bar and sees only the Calendar section. The user can view events by month, week, or list. The user can create, edit, and delete events. Every event has a title, date, time, time zone, and notes. A call also has a contact name and a phone number or link. An interview also has a company, role, interviewer, and a location or link.

**Why this priority**: The calendar is useful only if the user can see events and keep them up to date.

**Independent Test**: Open Calendar, create one event of each type, switch among month, week, and list views, edit one event, and delete another. Confirm the remaining events keep their details.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user chooses Calendar, **Then** Calendar is shown and the other sections are hidden.
2. **Given** Calendar is open, **When** the user chooses month, week, or list, **Then** events are shown in that view.
3. **Given** Calendar is open, **When** the user creates a Reminder, Call, Interview, or Other event, **Then** the event is saved with its title, date, time, time zone, and notes.
4. **Given** a call, **When** the user saves it, **Then** the contact name and the phone number or link are saved with it.
5. **Given** an interview, **When** the user saves it, **Then** the company, role, interviewer, and location or link are saved with it.
6. **Given** an existing event, **When** the user edits it, **Then** the updated details are kept.
7. **Given** an existing event, **When** the user deletes it and confirms, **Then** the event is removed from the calendar and its reminders are canceled.
8. **Given** an existing event, **When** the user deletes it and does not confirm, **Then** the event and its reminders stay.

---

### User Story 2 - Receive email reminders (Priority: P1)

Each event can have one or more email reminders: at the event time, 15 minutes before, 1 hour before, or 1 day before. A new event starts with a reminder 1 hour before. Reminders go only to the user's own verified email address. The email shows the title, the time with its time zone, and a link to the event. Private notes are left out. Reminders are still sent when the app is closed.

**Why this priority**: Reminders are the reason to add email to the calendar.

**Independent Test**: Verify an email address, create an event with the default reminder, and confirm the reminder email is sent to that address with the title, time, time zone, and event link, and without the notes.

**Acceptance Scenarios**:

1. **Given** a new event, **When** the user creates it without changing reminders, **Then** it has one reminder 1 hour before the event.
2. **Given** an event, **When** the user chooses one or more of the reminder times, **Then** those reminders are kept for that event.
3. **Given** a verified email address, **When** a reminder is due, **Then** the reminder is sent only to that address.
4. **Given** a reminder email, **When** the user opens it, **Then** it shows the event title, the time with its time zone, and a link to the event, and it does not show the event notes.
5. **Given** the app is closed, **When** a reminder becomes due, **Then** the reminder is still sent.
6. **Given** the Profile section, **When** the user saves an email address, **Then** that address is kept with the profile and is treated as verified without a confirmation email.
7. **Given** a saved profile email address, **When** a reminder is due, **Then** the reminder is sent only to that address.

---

### User Story 3 - Keep reminders correct when events change (Priority: P1)

Editing an event reschedules its reminders. Deleting an event cancels them. The same reminder is never sent twice. If sending fails, the app retries and shows the failed reminder. A missed reminder is sent late only if the event has not started. The user can send a test email.

**Why this priority**: A reminder that is late, duplicated, or left over after a change would be misleading.

**Independent Test**: Edit an event and confirm its reminder moves with it. Delete another event and confirm its reminder is canceled. Cause a send to fail and confirm the failure is shown and retried. Send a test email.

**Acceptance Scenarios**:

1. **Given** an event with reminders, **When** the user edits the event time, **Then** its reminders are rescheduled to the new time.
2. **Given** an event with reminders, **When** the user deletes the event, **Then** its reminders are canceled.
3. **Given** a reminder that was already sent, **When** the same reminder comes due again, **Then** it is not sent a second time.
4. **Given** a reminder that fails to send, **When** the failure happens, **Then** the app retries and shows the failed reminder.
5. **Given** a missed reminder, **When** the event has not started, **Then** the reminder is sent late.
6. **Given** a missed reminder, **When** the event has already started, **Then** the reminder is not sent.
7. **Given** a verified email address, **When** the user chooses Send test email, **Then** a test email is sent to that address.
8. **Given** the app page is closed, **When** a reminder is due and the local app service is still running, **Then** the reminder is still sent.

---

### Edge Cases

- What happens when the profile has no email address? Reminders are not sent, and the user is told to save an email address in Profile first.
- What happens when a reminder is set for a time that has already passed? It is sent late only if the event has not started.
- What happens when the event time zone differs from the user's current time zone? The reminder uses the event's time zone, and the email shows that time zone.
- What happens when the user removes every reminder from an event? No reminder email is scheduled for that event.
- What happens when the user tries to send a reminder to anyone other than the verified address? The reminder is not sent to that other address.
- What happens when Calendar is opened with no events? The chosen view is shown with no events.
- What happens when the user deletes an event? The app asks for confirmation. If the user confirms, the event is removed and its reminders are canceled. If the user does not confirm, the event and its reminders stay.
- Google sync, repeating events, and inviting other people are not part of this feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The nav bar MUST include Calendar, and Calendar MUST show only its own section.
- **FR-002**: Calendar MUST provide month, week, and list views.
- **FR-003**: Users MUST be able to create, edit, and delete events.
- **FR-004**: Event types MUST be Reminder, Call, Interview, and Other.
- **FR-005**: Every event MUST have a title, date, time, time zone, and notes.
- **FR-006**: A call MUST also have a contact name and a phone number or link.
- **FR-007**: An interview MUST also have a company, role, interviewer, and a location or link.
- **FR-008**: Each event MUST be able to have one or more email reminders at the event time, 15 minutes before, 1 hour before, or 1 day before.
- **FR-009**: A new event MUST default to one reminder 1 hour before the event.
- **FR-010**: Reminders MUST be sent only to the email address saved in the user's profile. For now, that saved address is treated as verified without a confirmation email.
- **FR-011**: A reminder email MUST show the title, the time with its time zone, and a link to the event, and MUST NOT include private notes.
- **FR-012**: Reminders MUST be sent even when the app is closed.
- **FR-013**: Editing an event MUST reschedule its reminders. Deleting an event MUST cancel its reminders.
- **FR-014**: The same reminder MUST NOT be sent twice.
- **FR-015**: If sending fails, the app MUST retry and MUST show the failed reminder.
- **FR-016**: A missed reminder MUST be sent late only if the event has not started.
- **FR-017**: The app MUST include a Send test email button.
- **FR-018**: Calendar MUST follow `docs/design/DESIGN.md`.
- **FR-019**: The feature MUST NOT include Google sync, repeating events, or inviting other people.
- **FR-020**: Profile MUST ask for an email address. The saved profile email address MUST be treated as verified without a confirmation email.
- **FR-021**: While the app page is closed, the local app service MUST keep running in the background so reminders can still be sent.
- **FR-022**: Deleting an event MUST ask for confirmation. Canceling that confirmation MUST keep the event and its reminders.

### Key Entities

- **Calendar Event**: One scheduled item. It has a type, title, date, time, time zone, and notes. A call also has contact details. An interview also has company, role, interviewer, and location details.
- **Email Reminder**: One reminder for one event, set for the event time or for 15 minutes, 1 hour, or 1 day before it.
- **Profile Email Address**: The email address saved in the user's profile. For now, saving it treats it as verified. It is the only address that receives reminders.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can open Calendar and create an event in under 2 minutes.
- **SC-002**: 100% of reminder emails go only to the verified email address.
- **SC-003**: 100% of reminder emails include the title, time with time zone, and event link, and 0% include the event notes.
- **SC-004**: 100% of edited events have their reminders rescheduled, and 100% of deleted events have their reminders canceled.
- **SC-005**: 0% of reminders are sent twice.
- **SC-006**: 100% of failed reminders are shown in the app.
- **SC-007**: A missed reminder is sent late only when the event has not started.

## Assumptions

- Calendar is added after Journals in the nav bar.
- Month view is the first view shown when Calendar opens.
- Notes are optional.
- A call needs either a phone number or a link. An interview needs either a location or a link.
- The user can choose more than one reminder time for the same event.
- Each nav link shows only its own section.
- Calendar follows `docs/design/DESIGN.md`, remains readable, and works at 375px and 1440px.
- For now, an email address saved in Profile is treated as verified without a confirmation email.
- Reminder choices stay at the event time, 15 minutes before, 1 hour before, or 1 day before. A new event defaults to 1 hour before.
- After the page is closed, the local app service keeps running in the background so reminders can still be sent.
