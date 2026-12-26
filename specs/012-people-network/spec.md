# Feature Specification: People Network

**Feature Branch**: `012-people-network`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "People section: my network and contact history.

- Add \"People\" to the nav bar. It shows only its own section.
- Add, edit and delete a person: name (required), email, phone, company,
  how I know them, notes. Warn me if the email or phone already exists.
- Each person has a contact log with many entries. \"Log contact\" asks:
  - Date: filled with today's date, and I can change it. No future dates.
  - How: Email, Phone call, Text, LinkedIn, In person, Video call, Other.
  - Result: No reply yet, Replied, Meeting scheduled, Referred me,
    Not able to help, Other. Plus a notes box.
  - Follow up? Yes or No. If yes, a follow-up date is required, with
    quick choices: 3 days, 1 week, 2 weeks, or pick a date.
- New entries never overwrite old ones. Show history newest first.
- Main list shows: name, company, last contacted, how, result, next
  follow-up. Search by name or company. Sort by follow-up date.
- Tabs: All, Follow up today, Overdue, Not contacted yet.
- Follow-ups appear in the Calendar and use its email reminders.
- Logging a new contact closes the open follow-up for that person. Each
  person has only one open follow-up at a time.
- I can also mark a follow-up done or move its date.
- Clicking an email or phone number opens my email or phone app.
- Ask before deleting a person, since it also deletes their history and
  follow-ups.
- Follow docs/design/DESIGN.md. Include empty, loading and error states.

Not included: importing contacts, sending messages from the app.
Ask me about anything unclear before finalizing the spec."

## Clarifications

### Session 2026-12-25

- Q: Are the quick follow-up choices counted from today or from the contact date? → A: Count from the contact date.
- Q: After the duplicate email or phone warning, can the user still save? → A: Warn and block the save. Each email and each phone can belong to only one person.
- Q: Can a People follow-up be edited or deleted from Calendar? → A: Yes. The user can edit or delete a People follow-up from Calendar.
- Q: If the follow-up date is before today, should it be saved? → A: Reject the save until the follow-up date is today or later. The contact is not saved with a past follow-up.
- Q: After you log a contact, can that history entry be changed or deleted? → A: Any saved contact can be edited or deleted, including a contact dated before today.
- Q: When any saved contact is deleted or edited, what related follow-up information should change with it? → A: Deleting a contact also deletes its follow-up and Calendar reminder. Editing a contact changes only that contact. The follow-up and reminder stay as they are.
- Q: Must How and Result both be chosen before a contact can be saved? → A: How and Result are both required. A contact cannot be saved until both are chosen.
- Q: Must Follow up be set to Yes or No before a contact can be saved? → A: Follow up starts as No. The user can save without changing it.
- Q: When a follow-up is on the Calendar, can its email reminder times be changed? → A: The user can change a follow-up's reminder times on Calendar, using the same choices as other Calendar events.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Keep a network of people (Priority: P1)

The user opens People from the nav bar and sees only the People section. The user can add, edit, and delete a person. A person has a required name, and may also have an email, phone, company, how the user knows them, and notes. If the email or phone is already saved for another person, the user is warned and the save is blocked. Each email and each phone can belong to only one person. The user is asked before a person is deleted, because deleting also removes that person's contact history and follow-ups.

**Why this priority**: The contact history is useful only if the user can keep a list of people.

**Independent Test**: Add a person with a name and optional details, edit those details, try to save another person with the same email or phone and confirm the warning and that the second person is not saved, then delete the first person after confirming. Confirm a canceled delete keeps the person.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user chooses People, **Then** People is shown and the other sections are hidden.
2. **Given** People is open, **When** the user adds a person with a name, **Then** the person is saved and shown in the list.
3. **Given** a new or edited person, **When** the name is blank, **Then** the person is not saved and the user is told the name is required.
4. **Given** a saved person, **When** the user edits the name, email, phone, company, how the user knows them, or notes, **Then** the updated details are kept.
5. **Given** a saved person with an email or phone, **When** the user adds or edits another person with that same email or phone, **Then** the user is warned that the email or phone already exists, and the person is not saved.
6. **Given** a saved person, **When** the user chooses to delete them, **Then** the app asks for confirmation and says that the person's history and follow-ups will also be deleted.
7. **Given** the delete confirmation, **When** the user confirms, **Then** the person, their contact history, and their follow-ups are removed.
8. **Given** the delete confirmation, **When** the user does not confirm, **Then** the person, their history, and their follow-ups stay.
9. **Given** a person with an email or phone, **When** the user clicks that email or phone, **Then** the user's email app or phone app opens for that address or number.

---

### User Story 2 - Log contacts and review history (Priority: P1)

Each person has a contact log. Logging a contact asks for the date, how the contact happened, the result, optional notes, and whether to follow up. How and Result are both required. A contact cannot be saved until both are chosen. Follow up starts as No, and the user can save without changing it. The date starts as today and can be changed, but it cannot be a future date. How is Email, Phone call, Text, LinkedIn, In person, Video call, or Other. Result is No reply yet, Replied, Meeting scheduled, Referred me, Not able to help, or Other. If follow-up is Yes, a follow-up date is required. The user can choose 3 days, 1 week, 2 weeks, or pick a date. The quick choices are counted from the contact date: 3 days, 7 days, or 14 days after that date. A follow-up date must be today or later. If a quick choice or a picked date is before today, the contact is not saved, and the user must choose today or a later date. A saved follow-up becomes overdue only after its date has passed. Each new entry is added to the history and does not replace an older entry. History is shown newest first. Any saved contact can be edited or deleted, including a contact dated before today. Editing a contact changes only that contact, including its date. The follow-up and Calendar reminder stay as they are. Deleting a contact also deletes that contact's follow-up and Calendar reminder.

**Why this priority**: Contact history is the main record of the user's network activity.

**Independent Test**: Log two contacts for one person on different dates, and confirm both entries remain, newest first, with their own date, how, result, and notes. Confirm a follow-up date before today is rejected. Edit one contact and confirm its follow-up stays unchanged. Delete the other contact and confirm its follow-up and Calendar reminder are removed.

**Acceptance Scenarios**:

1. **Given** a saved person, **When** the user opens Log contact, **Then** the date is filled with today's date.
2. **Given** Log contact, **When** the user changes the date to today or an earlier date and saves, **Then** the entry is kept with that date.
3. **Given** Log contact, **When** the user chooses a future date, **Then** the entry is not saved and the user is told the date cannot be in the future.
4. **Given** Log contact, **When** the user saves how, result, and notes, **Then** those values are kept with the entry.
5. **Given** Log contact, **When** How or Result is not chosen, **Then** the contact is not saved, and the user is told that How and Result are required.
6. **Given** Log contact, **When** the user opens it, **Then** Follow up starts as No.
7. **Given** Log contact with Follow up left as No, **When** the user saves, **Then** the contact is saved and no new follow-up is created.
8. **Given** Log contact with Follow up set to Yes, **When** the user saves without a follow-up date, **Then** the entry is not saved and the user is told a follow-up date is required.
9. **Given** Log contact with Follow up set to Yes and a contact date, **When** the user chooses 3 days, 1 week, or 2 weeks, **Then** the follow-up date is 3 days, 7 days, or 14 days after the contact date.
10. **Given** a quick follow-up choice or a picked follow-up date that is before today, **When** the user saves, **Then** the contact is not saved, and the user is told the follow-up date must be today or later.
11. **Given** Log contact with Follow up set to Yes, **When** the user picks today or a later date, **Then** that picked date is kept as the follow-up date.
12. **Given** a person who already has contact history, **When** the user logs another contact, **Then** the new entry is added and the older entries stay unchanged.
13. **Given** a person with more than one contact, **When** the user opens that person's history, **Then** the entries are shown newest first.
14. **Given** any saved contact, including one dated before today, **When** the user edits that contact, **Then** only that contact is updated, and its follow-up and Calendar reminder stay as they are.
15. **Given** an edited contact, **When** the user changes its date to today or an earlier date, **Then** the contact is kept with the new date and history is shown newest first.
16. **Given** an edited contact, **When** the user changes its date to a future date, **Then** the contact is not updated and the user is told the date cannot be in the future.
17. **Given** an edited contact, **When** How or Result is cleared, **Then** the contact is not updated, and the user is told that How and Result are required.
18. **Given** any saved contact, **When** the user deletes that contact, **Then** the contact, its follow-up, and its Calendar reminder are removed.
19. **Given** a deleted contact that was the newest contact, **When** the history is shown, **Then** last contacted, how, and result come from the contact that is now newest, or they are empty if no contact remains.

---

### User Story 3 - Find who to contact next (Priority: P1)

The main People list shows each person's name, company, last contacted date, how, result, and next follow-up. The user can search by name or company, and sort by follow-up date. Tabs show All, Follow up today, Overdue, and Not contacted yet. A person with no contact history has empty last contacted, how, and result. A person with no open follow-up has an empty next follow-up.

**Why this priority**: The list is how the user decides who needs attention today.

**Independent Test**: Save people in each tab state, search by part of a name and part of a company, sort by follow-up date, and confirm each tab shows only the matching people.

**Acceptance Scenarios**:

1. **Given** saved people, **When** the user opens People, **Then** the list shows name, company, last contacted, how, result, and next follow-up for each person.
2. **Given** a person with contact history, **When** the list is shown, **Then** last contacted, how, and result come from that person's newest remaining contact.
3. **Given** a person with an open follow-up, **When** the list is shown, **Then** next follow-up shows that follow-up date.
4. **Given** the People list, **When** the user searches by part of a name or company, **Then** only matching people are shown.
5. **Given** the People list, **When** the user sorts by follow-up date, **Then** people are ordered by their next follow-up date.
6. **Given** an open follow-up dated today, **When** the user opens Follow up today, **Then** that person is shown.
7. **Given** an open follow-up whose saved date has passed, **When** the user opens Overdue, **Then** that person is shown.
8. **Given** a person with no contact history, **When** the user opens Not contacted yet, **Then** that person is shown.
9. **Given** the All tab, **When** the user opens it, **Then** every saved person is shown.

---

### User Story 4 - Keep one open follow-up and see it on the calendar (Priority: P1)

Each person has only one open follow-up at a time. Logging a new contact closes that person's open follow-up. If the new contact asks for a follow-up, that new follow-up becomes the open one. The user can also mark a follow-up done, or move its date to today or a later date. Open follow-ups appear on the Calendar and use the Calendar email reminders. A new follow-up starts with a reminder 1 hour before. The user can change a follow-up's reminder times on Calendar, using the same choices as other Calendar events: at the follow-up time, 15 minutes before, 1 hour before, or 1 day before. Moving a follow-up date moves it on the Calendar and reschedules its reminders. Closing, completing, or deleting a follow-up removes it from the Calendar and cancels its reminders.

**Why this priority**: Follow-ups are how the user remembers the next contact, and missed reminders would defeat that purpose.

**Independent Test**: Log a contact with a follow-up, confirm it appears on Calendar, log another contact for the same person, and confirm the earlier follow-up is closed and only one open follow-up remains. Mark a follow-up done and confirm it leaves the Calendar.

**Acceptance Scenarios**:

1. **Given** a contact logged with Follow up set to Yes, **When** the contact is saved, **Then** that person has one open follow-up on the chosen date.
2. **Given** a person with an open follow-up, **When** the user logs a new contact for that person, **Then** the previous follow-up is closed.
3. **Given** a person with an open follow-up, **When** the user logs a new contact with Follow up set to Yes, **Then** the new follow-up is the only open follow-up for that person.
4. **Given** a person with an open follow-up, **When** the user marks it done, **Then** it is no longer open and it no longer appears as the next follow-up.
5. **Given** a person with an open follow-up, **When** the user moves its date to today or a later date, **Then** the next follow-up shows the new date.
6. **Given** a person with an open follow-up, **When** the user tries to move its date to a day before today, **Then** the date is not changed, and the user is told the follow-up date must be today or later.
7. **Given** an open follow-up, **When** the user opens Calendar, **Then** the follow-up appears on the Calendar on its date.
8. **Given** an open follow-up on the Calendar, **When** its reminder is due, **Then** the Calendar email reminder rules apply.
9. **Given** a new follow-up, **When** it appears on the Calendar, **Then** it starts with one reminder 1 hour before.
10. **Given** a follow-up on the Calendar, **When** the user changes its reminder times to one or more of the Calendar reminder choices, **Then** those reminder times are kept and scheduled.
11. **Given** an open follow-up, **When** the user moves its date to today or a later date, **Then** the Calendar date changes and its reminders are rescheduled.
12. **Given** an open follow-up, **When** it is closed, marked done, or removed by deleting the person, **Then** it is removed from the Calendar and its reminders are canceled.
13. **Given** a follow-up shown on the Calendar, **When** the user edits its date to today or a later date, or edits its time, **Then** the open follow-up in People shows the new date, and its reminders are rescheduled.
14. **Given** a follow-up shown on the Calendar, **When** the user tries to edit its date to a day before today, **Then** the date is not changed in People or on the Calendar, and the user is told the follow-up date must be today or later.
15. **Given** a follow-up shown on the Calendar, **When** the user deletes it on Calendar and confirms, **Then** that follow-up is closed in People, it leaves the Calendar, and its reminders are canceled. The person and contact history stay.
16. **Given** a follow-up delete on Calendar, **When** the user does not confirm, **Then** the follow-up stays open in People and on the Calendar.

---

### User Story 5 - See clear empty, loading, and error states (Priority: P2)

People follows `docs/design/DESIGN.md`. When there are no people, no search matches, or no people in the chosen tab, the page says so. While People is loading, the page shows that it is loading. If People cannot load or save, the page shows an error the user can understand.

**Why this priority**: The user asked for these states, and a blank or silent failure would look like the save did nothing.

**Independent Test**: Open People with no people saved, search for a name that is not saved, and confirm each empty message. Confirm a loading message appears before the list, and that a failed load or save shows an error.

**Acceptance Scenarios**:

1. **Given** no saved people, **When** the user opens People, **Then** the page says there are no people yet.
2. **Given** saved people, **When** a search or tab matches no one, **Then** the page says no people match.
3. **Given** People is opening, **When** the list is not ready yet, **Then** the page shows that it is loading.
4. **Given** People cannot load or a save fails, **When** the failure happens, **Then** the page shows an error message.
5. **Given** People is open, **When** the user views it at 375px or 1440px, **Then** the content and controls remain usable.

---

### Edge Cases

- What happens when the user saves a person with only a name? The person is saved. Email, phone, company, how the user knows them, and notes may be empty.
- What happens when email or phone is empty? An empty email or phone does not count as a duplicate.
- What happens when the user edits a person and leaves that person's own email or phone unchanged? That is not treated as a duplicate of someone else.
- What happens when the duplicate warning appears? The user is warned, and the person is not saved. The same email or phone cannot be saved for a second person.
- What happens when a quick follow-up choice or a picked date falls before today? The contact is not saved. The user must choose today or a later date.
- What happens when a saved follow-up date passes? The person appears under Overdue. A new follow-up cannot be saved with a date before today.
- What happens when the user moves a follow-up, or edits it on Calendar, to a date before today? The date is not changed, and the user is told the follow-up date must be today or later.
- What happens when the user edits or deletes a follow-up on Calendar? Editing the date or time updates the open follow-up in People and reschedules its reminders. The user can also change the reminder times to the same choices used by other Calendar events. Deleting it asks for confirmation, then closes the follow-up in People and cancels its reminders. The person and history stay.
- What happens when the user removes every reminder from a follow-up? No reminder email is scheduled for that follow-up. The follow-up stays on the Calendar.
- What happens when two people share the same name? Both can be saved. Names do not have to be unique.
- What happens when a search matches no one, or a tab is empty? The page says no people match.
- What happens when a person has never been contacted? Last contacted, how, and result are empty, and the person appears under Not contacted yet.
- What happens when a person has history but no open follow-up? Next follow-up is empty, and the person appears under All, not under Follow up today or Overdue.
- What happens when How or Result is not chosen? The contact is not saved or updated, and the user is told that How and Result are required. Notes can still be empty.
- What happens when the user edits a saved contact? Any saved contact can be edited, including one dated before today. Only that contact changes. Its follow-up and Calendar reminder stay as they are. The contact date can be changed to today or an earlier date, and it cannot be changed to a future date. How and Result must still be chosen.
- What happens when the user deletes a saved contact? The contact is removed, and that contact's follow-up and Calendar reminder are removed with it. If it was the newest contact, last contacted, how, and result come from the contact that is now newest. If no contact remains, those list values are empty.
- What happens when Follow up is left unchanged? It starts as No. The contact can be saved. No new follow-up is created, and any open follow-up for that person is closed.
- What happens when the user logs a contact with Follow up set to No? No new follow-up is created, and any open follow-up for that person is closed.
- What happens when the user marks a follow-up done without logging a new contact? The follow-up closes, the history stays, and the Calendar entry and its reminders are removed.
- What happens when a follow-up date is moved? The open follow-up keeps the same person, and the Calendar date and reminders move with it.
- What happens when the profile has no email address? The follow-up still appears on the Calendar, and the Calendar rule applies: reminders are not sent until an email address is saved in Profile.
- What happens when the user deletes a person? The app asks first. Confirming deletes the person, their history, their follow-ups, and the matching Calendar entries and reminders. Canceling keeps them.
- What happens when the user clicks an email or phone and no email or phone app is available? The address or number stays visible so the user can still read it.
- Importing contacts and sending messages from the app are not part of this feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The nav bar MUST include People, and People MUST show only its own section.
- **FR-002**: Users MUST be able to add, edit, and delete a person.
- **FR-003**: A person MUST have a name. Email, phone, company, how the user knows them, and notes MUST be optional.
- **FR-004**: The app MUST warn the user and MUST block the save when a saved email or phone already exists for another person. Each email and each phone MUST belong to only one person.
- **FR-005**: Each person MUST have a contact log that can hold many entries.
- **FR-006**: Log contact MUST ask for the date, how, result, notes, and whether to follow up. Follow up MUST start as No, and the user MUST be able to save without changing it.
- **FR-007**: The contact date MUST start as today's date, MUST be changeable, and MUST NOT be a future date.
- **FR-008**: How MUST be one of Email, Phone call, Text, LinkedIn, In person, Video call, or Other. How MUST be chosen before a contact is saved or updated.
- **FR-009**: Result MUST be one of No reply yet, Replied, Meeting scheduled, Referred me, Not able to help, or Other. Result MUST be chosen before a contact is saved or updated.
- **FR-010**: If Follow up is Yes, a follow-up date MUST be required. The user MUST be able to choose 3 days, 1 week, 2 weeks, or pick a date. The quick choices MUST be counted from the contact date: 3 days, 7 days, or 14 days after that date.
- **FR-011**: A follow-up date MUST be today or later when it is saved, moved, or edited. If the date is before today, the change MUST be rejected and the user MUST be told the follow-up date must be today or later. A saved follow-up MUST become overdue only after its date has passed.
- **FR-012**: A new contact entry MUST NOT overwrite an older entry.
- **FR-013**: Contact history MUST be shown newest first.
- **FR-014**: Users MUST be able to edit or delete any saved contact, including a contact dated before today. Editing a contact MUST change only that contact, including its date. The follow-up and Calendar reminder MUST stay as they are. An edited contact date MUST be today or earlier. Deleting a contact MUST also delete that contact's follow-up and Calendar reminder. After a delete, last contacted, how, and result MUST come from the newest remaining contact, or be empty if no contact remains.
- **FR-015**: The main list MUST show name, company, last contacted, how, result, and next follow-up.
- **FR-016**: Users MUST be able to search the list by name or company.
- **FR-017**: Users MUST be able to sort the list by follow-up date.
- **FR-018**: People MUST provide the tabs All, Follow up today, Overdue, and Not contacted yet.
- **FR-019**: Follow up today MUST show people whose open follow-up is dated today. Overdue MUST show people whose open follow-up is dated before today. Not contacted yet MUST show people with no contact history. All MUST show every saved person.
- **FR-020**: Open follow-ups MUST appear on the Calendar and MUST use the Calendar email reminders. A new follow-up MUST start with one reminder 1 hour before. The user MUST be able to change a follow-up's reminder times on Calendar to one or more of: at the follow-up time, 15 minutes before, 1 hour before, or 1 day before.
- **FR-021**: Logging a new contact MUST close the open follow-up for that person.
- **FR-022**: Each person MUST have only one open follow-up at a time.
- **FR-023**: Users MUST be able to mark a follow-up done and move its date to today or a later date.
- **FR-024**: Closing, completing, moving, or deleting a follow-up MUST update the Calendar and its reminders to match.
- **FR-025**: Users MUST be able to edit or delete a People follow-up from Calendar. Editing its date to today or a later date, or editing its time, MUST update the open follow-up in People and reschedule its reminders. Editing its reminder times MUST keep the chosen Calendar reminder choices. Editing its date to a day before today MUST be rejected. Deleting it MUST ask for confirmation, then close the follow-up in People and cancel its reminders, without deleting the person or contact history.
- **FR-026**: Clicking an email MUST open the user's email app. Clicking a phone number MUST open the user's phone app.
- **FR-027**: Deleting a person MUST ask for confirmation and MUST say that the person's history and follow-ups will also be deleted. Canceling MUST keep the person, history, and follow-ups.
- **FR-028**: People MUST follow `docs/design/DESIGN.md` and MUST remain usable at 375px and 1440px.
- **FR-029**: People MUST show empty, loading, and error states.
- **FR-030**: The feature MUST NOT include importing contacts or sending messages from the app.

### Key Entities

- **Person**: One person in the user's network. A person has a required name, and may have an email, phone, company, how the user knows them, and notes.
- **Contact Entry**: One logged contact for one person. It has a date, a required how, a required result, optional notes, and whether a follow-up was requested. New entries are added and do not replace older entries. Any saved entry can be edited or deleted. Deleting an entry also removes that entry's follow-up and Calendar reminder.
- **Follow-up**: The next planned contact for one person. A person has at most one open follow-up. It has a date that must be today or later when saved or changed, can be marked done or moved, and appears on the Calendar. A saved follow-up becomes overdue after its date passes.
- **Calendar Follow-up**: The Calendar entry and email reminders for an open follow-up. It uses the existing Calendar reminder rules.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can open People and add a person with a name in under 1 minute.
- **SC-002**: A user can log a contact, including an optional follow-up, in under 2 minutes.
- **SC-011**: 100% of saved contacts include both How and Result.
- **SC-003**: 100% of newly logged contacts are added to history, and 0% of older entries are replaced by a new log.
- **SC-010**: 100% of deleted contacts also remove that contact's follow-up and Calendar reminder, and 100% of edited contacts leave the follow-up and Calendar reminder unchanged.
- **SC-004**: 100% of people with an open follow-up dated today appear under Follow up today, and 100% of people whose saved follow-up date has passed appear under Overdue.
- **SC-009**: 100% of attempts to save, move, or edit a follow-up to a date before today are rejected.
- **SC-005**: 100% of open follow-ups appear on the Calendar on their date, and 0% of closed or deleted follow-ups remain on the Calendar.
- **SC-012**: 100% of follow-up reminder-time changes made on Calendar are kept and scheduled.
- **SC-006**: 100% of attempts to save an email or phone that already belongs to another person show a warning and do not save that person.
- **SC-007**: A user can find a saved person by name or company search on the first try.
- **SC-008**: Deleting a person always asks for confirmation, and a canceled delete leaves the person, history, and follow-ups in place.

## Assumptions

- People is added after Money in the nav bar.
- Each nav link shows only its own section.
- Today's date is the local date on the computer where the app is running.
- Email, phone, company, how the user knows them, notes, and contact notes are optional. How and Result are required on every saved contact.
- A blank name is rejected. Leading and trailing spaces are removed from the name before saving.
- Email comparison ignores letter case and surrounding spaces. Phone comparison ignores spaces, dashes, and parentheses.
- The duplicate check applies when adding or editing a person, and it ignores that person's own saved email and phone.
- Last contacted, how, and result on the main list come from the newest contact entry.
- Next follow-up on the main list is the date of the open follow-up, or empty when there is none.
- Search matches part of a name or company and ignores letter case.
- The list starts on the All tab. Sorting by follow-up date shows the soonest open follow-up first, and people with no open follow-up after them.
- Quick follow-up choices are offered only after Follow up is set to Yes. One week means 7 days after the contact date, and 2 weeks means 14 days after the contact date.
- A follow-up date must be today or later when it is saved, moved, or edited in People or on Calendar. Overdue applies only after a saved follow-up date has passed.
- Follow up starts as No on a new contact. Leaving it as No, or setting it to No, closes any open follow-up and does not create a new one.
- Editing the Follow up value on a saved contact changes only that contact record. It does not create, close, or move a follow-up.
- Any saved contact can be edited or deleted. A new log still does not overwrite an older entry.
- Editing a contact does not ask to update the follow-up or Calendar reminder. Those stay as they are unless the user changes them separately.
- Deleting a contact removes the follow-up and Calendar reminder that belong to that contact. A follow-up that belongs to a different contact stays.
- A new People follow-up appears on the Calendar as a follow-up for that person, on the follow-up date, at 9:00 in the computer's local time zone, with the Calendar default reminder of 1 hour before. The user can later edit that date, time, or reminder times on Calendar.
- Follow-up reminder choices are the same as other Calendar events: at the follow-up time, 15 minutes before, 1 hour before, or 1 day before. The user can choose more than one.
- Deleting a follow-up on Calendar uses the same confirmation as deleting a Calendar event.
- Calendar reminder emails for a follow-up follow the existing Calendar rules: they go only to the profile email address, they can be sent when the app page is closed, and they are not sent twice.
- Marking a follow-up done does not add a contact entry.
- People follows `docs/design/DESIGN.md`, meets readable contrast, and works at 375px and 1440px.
- Importing contacts and sending messages from the app are out of scope. Clicking an email or phone only opens the user's own email or phone app.
