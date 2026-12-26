# Feature Specification: Jobs and EDD Record

**Feature Branch**: `013-jobs-edd-record`

**Created**: 2026-12-25

**Status**: Draft

**Input**: User description: "Jobs section and EDD work-search record.

- Add \"Jobs\" to the nav bar, with tabs: Applications, Resumes, EDD record.
- Application fields: date applied (defaults to today), company, company
  address, position, type of work, job ID (optional), where I found it,
  link, job description text, person contacted, result, notes.
- Status: Saved, Applied, Interview, Offer, Rejected, No response.
- Keep a history of status changes with dates. Warn me about duplicates.
- Save the full job description, since postings get taken down.
- Show anyone in People who works at that company, with a button to add
  a follow-up.
- Resumes: upload several versions, choose a main one, and record which
  version was used for each application.
- EDD record: group by week, Sunday to Saturday. Show date, company,
  address, person contacted, type of work and result. Include other
  work-search activities I add by hand. Flag missing fields.
- Export the chosen weeks as PDF and CSV. \"Saved\" jobs are not included.
- Optional reminder every two weeks to certify, with a link to myEDD.
- Never submit to EDD or suggest how to answer its questions.

Ask me about anything unclear before finalizing the spec."

## Clarifications

### Session 2026-12-26

- Q: When should Jobs warn about a duplicate application, and can it still be saved? → A: An application with the same company and the same position as another saved application is a duplicate. The app warns and blocks the save.
- Q: Is the application result the same as its status, or a separate field? → A: Result is the same as status. The EDD record shows the status as the result.
- Q: Which applications appear on a week's EDD record, and which date places them there? → A: An application appears in the week of its date applied, and again in any later week when its status changes. Saved jobs are left out.
- Q: When the status changes, can the user choose the date of that change? → A: The status change date starts as today and can be changed to today or an earlier date. It cannot be in the future.
- Q: If a job is saved first and applied to later, what is its date applied? → A: Date applied is the date the user applied for that job. A Saved job has no date applied. When the status first changes from Saved, date applied starts as that status change date and can be edited. An application first saved with any status other than Saved has a date applied that starts as today.
- Q: How should the certification reminder reach the user when it is on? → A: As a Calendar reminder every 14 days from a first date the user chooses. It uses the normal Calendar email reminders and includes the myEDD link.
- Q: Can a resume version recorded on an application be deleted? → A: No. The delete is blocked while any application uses that version, and the user is told which applications use it.
- Q: When an application already appears on the EDD record, can it be deleted? → A: No. Deleting is blocked for any application that appears on the EDD record. Only Saved jobs can be deleted.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Track job applications (Priority: P1)

The user opens Jobs from the nav bar and sees only the Jobs section. Jobs has the tabs Applications, Resumes, and EDD record. On Applications, the user can add and edit a job application. Only an application whose current status is Saved can be deleted. An application that appears on the EDD record cannot be deleted. An application can include the date applied, company, company address, position, type of work, job ID, where the user found it, link, job description text, person contacted, result, and notes. The result is the application's status: Saved, Applied, Interview, Offer, Rejected, or No response. Date applied is the date the user applied for the job. A Saved job has no date applied. When the status first changes from Saved, date applied starts as that status change date. When an application is first saved with any other status, date applied starts as today. The user can change date applied to today or an earlier date. Job ID is optional. The user can save the full job description so it remains after the posting is taken down. When the status changes, the app keeps a history of those changes with dates. An application with the same company and the same position as another saved application is a duplicate. The app warns the user and blocks the save.

**Why this priority**: The application list is the record the rest of Jobs depends on.

**Independent Test**: Add an application with a job description and status, change the status, and confirm the new status and the dated status history are both kept. Try to save another application with the same company and position, and confirm the warning and that the second application is not saved.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user chooses Jobs, **Then** Jobs is shown and the other sections are hidden.
2. **Given** Jobs is open, **When** the user opens Applications, Resumes, or EDD record, **Then** that tab is shown.
3. **Given** Applications is open, **When** the user adds an application with any status other than Saved, **Then** the date applied is filled with today's date and can be changed to today or an earlier date.
4. **Given** Applications is open, **When** the user adds an application with status Saved, **Then** it has no date applied.
5. **Given** a Saved application, **When** the user first changes its status from Saved, **Then** date applied is filled with that status change date and can be edited.
6. **Given** a new or edited application, **When** the user saves the listed application fields and a status, **Then** those values are kept.
7. **Given** an application, **When** the user saves a job description, **Then** the full saved description can be opened later.
8. **Given** a saved application, **When** the user changes its status, **Then** the change date starts as today, the new status is kept, and the status history shows that change with its date.
9. **Given** a status change, **When** the user sets its date to today or an earlier date, **Then** the change is kept with that date. **When** the user sets a future date, **Then** the change is not saved and the user is told the date cannot be in the future.
10. **Given** a saved application, **When** the user adds or edits another application with the same company and the same position, **Then** the app warns that the application already exists, and the application is not saved.
11. **Given** a saved application, **When** the user edits it and keeps its own company and position, **Then** that is not treated as a duplicate.
12. **Given** an application, **When** the user looks for its result, **Then** the result is the application's status.
13. **Given** an application whose current status is Saved, **When** the user deletes it and confirms, **Then** the application, its job description, and its status history are removed.
14. **Given** an application that appears on the EDD record, **When** the user tries to delete it, **Then** the delete is blocked and the user is told that applications on the EDD record cannot be deleted.

---

### User Story 2 - See people at the company and add a follow-up (Priority: P1)

When the user opens an application, Jobs shows anyone in People whose company matches that application's company. Each matching person has a button to add a follow-up. The follow-up uses the existing People follow-up rules: one open follow-up per person, a follow-up date that is today or later, and the follow-up appears on the Calendar.

**Why this priority**: A saved network is useful during a job search only if the user can see who they already know at that company.

**Independent Test**: Save a person in People with a company, save an application with the same company, open the application, and confirm that person is shown. Use the follow-up button and confirm the person has an open follow-up.

**Acceptance Scenarios**:

1. **Given** a saved person whose company matches an application, **When** the user opens that application, **Then** that person is shown.
2. **Given** no saved person matches the application company, **When** the user opens that application, **Then** the page says no people from that company are saved.
3. **Given** a matching person with no open follow-up, **When** the user uses the follow-up button and chooses a date of today or later, **Then** that person has one open follow-up on that date.
4. **Given** a matching person who already has an open follow-up, **When** the user uses the follow-up button, **Then** the app does not create a second open follow-up, and the user can see the existing follow-up.

---

### User Story 3 - Keep resume versions (Priority: P1)

On Resumes, the user can upload several resume versions and choose one main version. Each application can record which resume version was used for that application. A resume version cannot be deleted while any application uses it. The app tells the user which applications use it.

**Why this priority**: The user needs to know which resume went with which application.

**Independent Test**: Upload two resume versions, mark one as main, attach one version to an application, and confirm the main version and the application's recorded version are both kept.

**Acceptance Scenarios**:

1. **Given** Resumes is open, **When** the user uploads a resume version, **Then** that version is saved and shown in the list.
2. **Given** more than one saved resume version, **When** the user chooses one as the main version, **Then** only that version is marked main.
3. **Given** saved resume versions, **When** the user records one version on an application, **Then** that application shows the chosen version.
4. **Given** an application with no resume version recorded, **When** the user opens that application, **Then** the resume version is empty.
5. **Given** a resume version recorded on one or more applications, **When** the user tries to delete it, **Then** the delete is blocked and the user is told which applications use that version.
6. **Given** a resume version not recorded on any application, **When** the user deletes it and confirms, **Then** the version is removed.

---

### User Story 4 - Review the weekly EDD work-search record (Priority: P1)

On EDD record, the user sees work-search activity grouped by week, Sunday through Saturday. Each row shows the date, company, address, person contacted, type of work, and result. The record includes job applications and other work-search activities the user adds by hand. Missing fields are flagged. The app does not fill in missing values and does not suggest how to answer EDD questions.

An application appears in the week of its date applied. It appears again in each later week when its status changes. A later week has one row for that application, dated with the last status change in that week, and its result is that status. A status change in the same week as the date applied does not add a second row. The date-applied row shows the last status change dated on or before the end of that week. If no status change is dated by then, the row shows the first status change dated after that week. Saved is never shown as an EDD result. An application whose current status is Saved is left out of the EDD record, and a status change to Saved does not add a row.

The user can add, edit, and delete a hand-entered work-search activity. A hand-entered activity uses the same six record fields.

**Why this priority**: The weekly record is the work-search history the user keeps in case EDD asks for it.

**Independent Test**: Save an Applied application and a hand-entered activity in the same Sunday-to-Saturday week, and one activity in another week. Change the application to Interview in a later week. Confirm the application appears in both weeks with the correct result, each week shows only its own rows, the six fields appear, and any missing field is flagged.

**Acceptance Scenarios**:

1. **Given** saved applications and hand-entered activities, **When** the user opens EDD record, **Then** the rows are grouped by week from Sunday through Saturday.
2. **Given** a week with activity, **When** that week is shown, **Then** each row shows the date, company, address, person contacted, type of work, and result.
3. **Given** a hand-entered work-search activity, **When** the user saves it, **Then** it appears in the week of its date.
4. **Given** a record row with an empty company, address, person contacted, type of work, or result, **When** the week is shown, **Then** each missing field is flagged.
5. **Given** EDD record is open, **When** the user looks at the page, **Then** the app does not suggest how to answer EDD questions.
6. **Given** an application whose current status is not Saved, **When** EDD record is shown, **Then** the application appears in the week of its date applied.
7. **Given** an application whose status changes in a later week, **When** EDD record is shown, **Then** the application appears again in that later week, dated with that week's last status change, with that status as the result.
8. **Given** an application whose status changes more than once in one later week, **When** that week is shown, **Then** the application appears once in that week with the last status change dated that week.
9. **Given** an application whose status changes in the same week as its date applied, **When** that week is shown, **Then** the application appears only once in that week.
10. **Given** an application whose current status is Saved, **When** EDD record is shown, **Then** that application does not appear in any week.
11. **Given** a status changes in a later week, **When** an earlier week is shown, **Then** the earlier week's row keeps the status dated for that earlier week.

---

### User Story 5 - Export chosen weeks (Priority: P2)

The user can choose one or more weeks and export those weeks as PDF and as CSV. Jobs with status Saved are not included in the export. The export includes the same record fields shown for those weeks, including hand-entered activities.

**Why this priority**: The user needs a copy of the record they can keep or print.

**Independent Test**: Save a Saved job, an Applied job, and a hand-entered activity in the same week. Export that week as PDF and CSV, and confirm the Saved job is absent and the other two rows are present.

**Acceptance Scenarios**:

1. **Given** EDD record, **When** the user chooses one or more weeks and exports PDF, **Then** a PDF of those weeks is created.
2. **Given** EDD record, **When** the user chooses one or more weeks and exports CSV, **Then** a CSV of those weeks is created.
3. **Given** a job with status Saved in a chosen week, **When** the user exports that week, **Then** the Saved job is not in the PDF or CSV.
4. **Given** a chosen week, **When** the export is created, **Then** it includes the date, company, address, person contacted, type of work, and result for each included row.

---

### User Story 6 - Get an optional certification reminder (Priority: P2)

The user can turn on a reminder to certify every two weeks. When turning it on, the user chooses the first reminder date. The reminder then appears on the Calendar every 14 days from that date and uses the normal Calendar email reminders. The reminder includes a link to myEDD. The reminder is optional and starts off. The app never submits anything to EDD and never suggests how to answer EDD questions.

**Why this priority**: Certification is time-sensitive, but the user asked for the reminder to be optional.

**Independent Test**: Leave the reminder off and confirm no certification reminder is created. Turn it on, confirm a reminder appears with a myEDD link, and confirm the app does not submit anything to EDD.

**Acceptance Scenarios**:

1. **Given** Jobs is opened for the first time, **When** the user has not turned the reminder on, **Then** no certification reminder is active.
2. **Given** the certification reminder is off, **When** the user turns it on and chooses a first date, **Then** a certification reminder appears on the Calendar on that date and every 14 days after it.
3. **Given** an active certification reminder, **When** the user opens it on the Calendar or in its reminder email, **Then** it includes a link to myEDD.
4. **Given** an active certification reminder, **When** its Calendar reminder is due, **Then** the normal Calendar email reminder rules apply.
5. **Given** the certification reminder is on, **When** the user turns it off, **Then** future certification reminders are removed from the Calendar and their emails are canceled.
6. **Given** Jobs is in use, **When** any Jobs action finishes, **Then** nothing has been submitted to EDD.
---

### User Story 7 - See clear empty, loading, and error states (Priority: P3)

Jobs follows `docs/design/DESIGN.md`. When a tab has nothing to show, the page says so. While Jobs is loading, the page shows that it is loading. If Jobs cannot load or save, the page shows an error the user can understand.

**Why this priority**: A blank page or a silent failure would look like the record was lost.

**Independent Test**: Open each Jobs tab with no saved items, confirm each empty message, confirm a loading message appears before the content, and confirm a failed load or save shows an error.

**Acceptance Scenarios**:

1. **Given** no saved applications, resume versions, or EDD rows, **When** the user opens each Jobs tab, **Then** that tab says there is nothing saved yet.
2. **Given** Jobs is opening, **When** the content is not ready yet, **Then** the page shows that it is loading.
3. **Given** Jobs cannot load or a save fails, **When** the failure happens, **Then** the page shows an error message.
4. **Given** Jobs is open, **When** the user views it at 375px or 1440px, **Then** the content and controls remain usable.

### Edge Cases

- What happens when the user opens a new application? If its status is not Saved, the date applied is today, and the user can change it to today or an earlier date. If its status is Saved, it has no date applied.
- What happens when a Saved job is applied to later? When the status first changes from Saved, date applied becomes that status change date. The user can edit it.
- What happens when an application goes back to Saved after it was applied to? It keeps its date applied, but it is left out of the EDD record while its current status is Saved. Because its current status is Saved, it can be deleted.
- What happens when the user tries to delete an application on the EDD record? The delete is blocked, and the user is told that applications on the EDD record cannot be deleted.
- What happens when date applied is set to a future date? The application is not saved, and the user is told the date cannot be in the future.
- What happens when job ID is left blank? The application can still be saved.
- What happens when the job posting is later taken down? The saved job description stays with the application.
- What happens when the status changes more than once? Each change is kept in the status history with its date. An earlier history entry is not replaced.
- What happens when the user records a status change late? The change date can be set to the earlier day it happened. A future change date is rejected.
- What happens when another application has the same company and position? The app warns the user and blocks the save. Matching ignores letter case and surrounding spaces. The same company with a different position, or the same position at a different company, can be saved.
- What happens when the user edits an application and keeps its own company and position? That is not a duplicate.
- What happens when the status changes in a later week? The application appears again in that week on the EDD record. Earlier weeks keep the status dated for those weeks.
- What happens when the status changes more than once in one later week? The application appears once in that week, with the last status change dated that week.
- What happens when the status changes in the same week as the date applied? No second row is added. The date-applied row shows the last status change dated that week.
- What happens when an application goes back to Saved? Its current status is Saved, so it is left out of the EDD record and exports.
- What happens when no person in People matches the application company? The application says no people from that company are saved.
- What happens when the matching person already has an open follow-up? The follow-up button does not create a second open follow-up.
- What happens when the user uploads a second resume and marks it main? The previous main version is no longer main.
- What happens when the user tries to delete a resume version used by an application? The delete is blocked, and the user is told which applications use it. The user can delete it after changing or clearing the version on those applications.
- What happens when the main resume version is deleted? If other versions remain, none is main until the user chooses one. A main version that is used by an application cannot be deleted.
- What happens when an EDD field is empty? The missing field is flagged. The app does not invent a value.
- What happens when a week has no work-search activity? That week says there is no activity.
- What happens when the user exports weeks that include a Saved job? The Saved job is left out of the PDF and CSV.
- What happens when the certification reminder is left off? No certification reminder is created.
- What happens when the certification reminder is turned off? Future certification reminders are removed from the Calendar and their emails are canceled.
- What happens when the profile has no email address? The certification reminder still appears on the Calendar, and the Calendar rule applies: reminder emails are not sent until an email address is saved in Profile.
- What happens when the user follows the myEDD link? The user's browser opens myEDD. The app does not log in, submit a certification, or suggest answers.
- Submitting to EDD and suggesting answers to EDD questions are not part of this feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The nav bar MUST include Jobs, and Jobs MUST show only its own section.
- **FR-002**: Jobs MUST provide the tabs Applications, Resumes, and EDD record.
- **FR-003**: Users MUST be able to add and edit a job application. Users MUST be able to delete only an application whose current status is Saved. The app MUST block deleting any application that appears on the EDD record and MUST tell the user why.
- **FR-004**: An application MUST be able to include date applied, company, company address, position, type of work, job ID, where the user found it, link, job description text, person contacted, status, and notes. Job ID MUST be optional. The application result MUST be its status.
- **FR-005**: Date applied MUST be the date the user applied for the job. A Saved job MUST have no date applied. When an application is first saved with a status other than Saved, date applied MUST start as today. When the status first changes from Saved, date applied MUST start as that status change date. Date applied MUST be changeable and MUST NOT be a future date.
- **FR-006**: Users MUST be able to save the full job description with the application, and that saved description MUST remain available later.
- **FR-007**: An application status MUST be one of Saved, Applied, Interview, Offer, Rejected, or No response.
- **FR-008**: The app MUST keep a history of status changes with dates. A new status change MUST NOT replace an earlier history entry. A status change date MUST start as today, MUST be changeable, and MUST NOT be a future date.
- **FR-009**: When an added or edited application has the same company and the same position as another saved application, the app MUST warn the user and MUST block the save. Each company and position pair MUST belong to only one application.
- **FR-010**: An application MUST show people saved in People whose company matches the application company.
- **FR-011**: Each matching person MUST have a button to add a follow-up. Adding a follow-up MUST follow the existing People rule of one open follow-up per person, and the follow-up date MUST be today or later.
- **FR-012**: Users MUST be able to upload several resume versions and choose one main version.
- **FR-013**: Each application MUST be able to record which resume version was used. A resume version MUST NOT be deleted while any application uses it, and the app MUST tell the user which applications use it.
- **FR-014**: EDD record MUST group activity by week, from Sunday through Saturday.
- **FR-015**: Each EDD record row MUST show date, company, address, person contacted, type of work, and result.
- **FR-016**: EDD record MUST include job applications and other work-search activities the user adds by hand. An application whose current status is not Saved MUST appear in the week of its date applied, and again in each later week when its status changes. A later-week row MUST use the date and status of the last status change in that week. A status change in the same week as the date applied MUST NOT add a second row. The date-applied row MUST show the last status change dated on or before the end of that week, or, if none is dated by then, the first status change dated after that week. Saved MUST NOT appear as an EDD result, and a status change to Saved MUST NOT add a row.
- **FR-017**: Users MUST be able to add, edit, and delete a hand-entered work-search activity.
- **FR-018**: EDD record MUST flag missing fields and MUST NOT invent missing values.
- **FR-019**: Users MUST be able to choose one or more weeks and export those weeks as PDF and as CSV.
- **FR-020**: Jobs with status Saved MUST NOT be included in the PDF or CSV export.
- **FR-021**: Users MUST be able to turn on or turn off an optional reminder to certify every two weeks. The reminder MUST start off. Turning it on MUST ask for a first reminder date. An active reminder MUST appear on the Calendar on that date and every 14 days after it, MUST use the normal Calendar email reminders, and MUST include a link to myEDD. Turning it off MUST remove future certification reminders from the Calendar and cancel their emails.
- **FR-022**: The app MUST NOT submit anything to EDD and MUST NOT suggest how to answer EDD questions.
- **FR-023**: Jobs MUST follow `docs/design/DESIGN.md` and MUST remain usable at 375px and 1440px.
- **FR-024**: Jobs MUST show empty, loading, and error states.
- **FR-025**: An application's EDD result MUST be the status shown for that row. A hand-entered activity's result MUST be the text the user enters.
- **FR-026**: A status change in a later week MUST NOT change an earlier week's EDD row.

### Key Entities

- **Job Application**: One job the user saved or applied to. It can include the application fields, the full job description, the current status, the resume version used, and notes. Its result is its status. Its company and position pair is unique.
- **Status Change**: One dated change to an application's status. Earlier changes stay in the history. A status change in a later week adds that application to that week's EDD record.
- **Resume Version**: One uploaded resume. One version can be marked as the main version. A version used by any application cannot be deleted.
- **Work-Search Activity**: One EDD record row. It may come from a job application or from an activity the user adds by hand. It has a date, company, address, person contacted, type of work, and result.
- **Certification Reminder**: An optional reminder to certify. It has an on or off setting and a first date. While on, it appears on the Calendar every 14 days, uses Calendar email reminders, and includes a link to myEDD.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can open Jobs and save an application with a company and position in under 2 minutes.
- **SC-002**: 100% of saved job descriptions remain available after they are saved.
- **SC-003**: 100% of status changes are kept in history with a date, and 0% of earlier status-history entries are replaced by a later change.
- **SC-004**: A user can find a matching person from People on an application and add a follow-up on the first try.
- **SC-005**: A user can upload two resume versions, mark one as main, and record a version on an application in under 2 minutes.
- **SC-006**: 100% of EDD record rows are grouped into the Sunday-through-Saturday week of their date.
- **SC-007**: 100% of EDD record rows with an empty company, address, person contacted, type of work, or result show a missing-field flag.
- **SC-008**: 100% of PDF and CSV exports of chosen weeks leave out jobs with status Saved.
- **SC-009**: When the certification reminder is off, 0 certification reminders are active. When it is on, the user can open a myEDD link from the reminder.
- **SC-010**: 0 Jobs actions submit information to EDD or suggest how to answer an EDD question.
- **SC-011**: 100% of attempts to save a second application with the same company and position show a warning and do not save it.
- **SC-013**: 100% of attempts to delete an application on the EDD record are blocked.
- **SC-012**: 100% of non-Saved applications appear in the week of their date applied, and 100% of later-week status changes add that application to that later week once.

## Assumptions

- Jobs is added after People in the nav bar.
- Each nav link shows only its own section.
- Jobs requires a saved profile with a name, the same as the other sections.
- Today's date is the local date on the computer where the app is running.
- Company and position are required to save an application. The other application fields may be empty, and empty EDD fields are flagged on the EDD record.
- A new application starts with status Saved unless the user chooses another status.
- The first saved status is also kept in the status history with its date.
- A status change date starts as the local date today. The user can change it to today or an earlier date. EDD weeks use that status change date.
- Deleting a Saved application asks for confirmation. Canceling keeps the application, its job description, and its status history. Applications on the EDD record stay so the work-search history is kept.
- Company matching between an application and a person ignores letter case and surrounding spaces.
- The follow-up button asks for a follow-up date, with the same quick choices used by People: 3 days, 1 week, 2 weeks, or a picked date, counted from today. If the person already has an open follow-up, the button shows that follow-up instead of creating another.
- Adding a follow-up from Jobs does not log a People contact entry.
- Resume versions use the same file types and size limit already used for uploaded files in this app. A resume version that no application uses can be removed after confirmation. The user can download a saved version.
- The first uploaded resume becomes the main version until the user chooses another.
- An application may have no resume version recorded.
- A hand-entered work-search activity uses the same six EDD fields. Its date is required. Its result is free text. Its other fields may be empty and are flagged when missing.
- An application whose current status is Saved does not appear on the EDD record, matching the export rule.
- Duplicate matching for company and position ignores letter case and surrounding spaces.
- If the user changes the date applied, the application's EDD rows move to match the new date. Status-change rows keep their status-change dates.
- A certification reminder, when turned on, appears on the Calendar every 14 days. The user chooses the first reminder date, which must be today or later. Each reminder is at 9:00 in the computer's local time zone with the Calendar default email reminder of 1 hour before. The reminder uses the existing Calendar reminder rules and includes a link to myEDD in the event and its email.
- Only upcoming certification reminders need to be on the Calendar. Past reminders that were shown stay on the Calendar after the reminder is turned off.
- Repeating events in general remain out of scope for Calendar. Only the certification reminder repeats.
- The myEDD link opens `https://myedd.edd.ca.gov/`.
- Jobs does not log in to EDD, submit a certification, or suggest answers to EDD questions.
- Jobs follows `docs/design/DESIGN.md`, meets readable contrast, and works at 375px and 1440px.
