# Research: Jobs and EDD Record

## Where Jobs rules are enforced

- **Decision**: Enforce application, status, duplicate, resume, EDD week, export, and certification reminder rules in backend Python. The frontend saves records and shows what the backend returns. pytest covers the rules.
- **Rationale**: Duplicate blocking, delete blocking, and the EDD week rows must stay correct after a refresh and must match the exported files. One backend rule set lets the page, CSV, and PDF share the same rows.
- **Alternatives considered**: Building EDD weeks in the browser. The exports would then need a second copy of the same rules.

## Duplicate applications

- **Decision**: Compare company and position after trimming surrounding spaces and ignoring letter case. If another application has the same pair, return `409` and do not save. An application keeping its own company and position is not a duplicate.
- **Rationale**: This is the clarified rule and the spec assumption for matching.
- **Alternatives considered**: Warning and still saving, or matching by job ID or link. Both were rejected during clarification.

## Date applied and status history

- **Decision**: A Saved application has no date applied. An application first saved with any other status gets a date applied that starts as today. When the status first changes from Saved, date applied starts as that status change date. Date applied and every status change date must be today or earlier.
- **Decision**: The status history keeps one row per status change. The first row is created when the application is saved. When the first status other than Saved is set, that history row is the application start, and its date follows date applied. Editing date applied also moves that start row, so the two never disagree.
- **Decision**: A status change sends the new status and a change date that starts as today. A change to the same status as the current status is rejected. Saved history rows are not edited or deleted.
- **Rationale**: Date applied is the day the user applied. Tying the start row to date applied stops a backdated application from creating a second EDD row in the week it was entered.
- **Alternatives considered**: Recording every history row with the save date only. A late entry would then land in the wrong EDD week.

## EDD weeks

- **Decision**: A week runs Sunday through Saturday in the computer's local dates. Weeks are built when requested and are not stored.
- **Decision**: An application whose current status is Saved has no EDD rows. Every other application has one row in the week of its date applied. That row's result is the last status change dated on or before that Saturday. If none is dated by then, the row uses the first status change dated after that week. Saved is never shown as a result.
- **Decision**: In each later week with status changes, the application has one row, dated with the last non-Saved status change in that week, showing that status. A change to Saved adds no row. Changes in the date-applied week add no second row.
- **Decision**: A hand-entered activity has one row in the week of its date. Its result is the text the user entered.
- **Decision**: Every row carries date, company, company address, person contacted, type of work, and result, plus the list of empty fields among company, address, person contacted, type of work, and result. Missing values are flagged and never filled in.
- **Decision**: The EDD record shows every week from the earliest row's week through the current week, newest first. A week with no rows says there is no activity. With no rows at all, the tab shows its empty state.
- **Rationale**: These rules follow the clarified answers. A later status change cannot rewrite an earlier week because each earlier row reads only status changes dated up to its own week.
- **Alternatives considered**: Storing EDD rows when statuses change. Stored rows would need repair whenever date applied or a hand-entered activity changes.

## Export

- **Decision**: Export uses the same rows as the EDD record for the chosen weeks. Jobs with current status Saved never appear. CSV is UTF-8 with a byte order mark so spreadsheet apps read accented names. Columns: week, date, company, company address, person contacted, type of work, result, and missing fields.
- **Decision**: PDF is written by a small standard-library writer in `backend/app/jobs_pdf.py`. It uses the built-in Helvetica font on US Letter pages turned sideways, with a title, each chosen week as a heading, and one table row per record row. Long text wraps. Missing fields print as `Missing`. Characters the built-in font cannot draw are replaced with `?`. The CSV keeps the exact text.
- **Rationale**: The constitution prefers the standard library and few dependencies. The PDF is a plain table, so a small writer is enough. pytest can read the file back with `pypdf`, which is already installed.
- **Alternatives considered**: A PDF library such as ReportLab, and the browser print dialog. A library adds a dependency for one simple table. The print dialog cannot be tested by pytest and does not create a file the same way each time.

## Resumes

- **Decision**: Resume versions are uploaded with the same file types and 10 MB limit as termination files, and stored in the existing uploads folder with their own records. The first upload becomes main. Choosing a main version clears main from the others. Deleting a version used by any application returns `409` with those applications' company and position. Deleting the main version when it is unused leaves no main version until the user chooses one.
- **Rationale**: Reusing the existing upload rules keeps one set of file limits. Blocking a used delete is the clarified rule.
- **Alternatives considered**: Storing resumes as termination files. That would mix resumes into the Termination files section.

## Application deletes

- **Decision**: Only an application whose current status is Saved can be deleted. Any other application returns `409`, and the page explains that applications on the EDD record cannot be deleted. Deleting a Saved application also removes its status history.
- **Rationale**: This is the clarified rule. An application that went back to Saved is off the EDD record, so it can be deleted.
- **Alternatives considered**: Deleting with a warning, and keeping fixed copies of EDD rows. Both were rejected during clarification.

## People at the company and follow-ups

- **Decision**: An application shows People whose company matches its company after trimming and ignoring letter case. Each match shows its open follow-up date when it has one.
- **Decision**: Add `POST /api/people/{id}/follow-ups` in the People API. It takes a picked date or a quick choice of 3 days, 1 week, or 2 weeks counted from today. The date must be today or later. If the person already has an open follow-up, it returns `409` with that follow-up, and the page shows it. It creates the same Calendar reminder as People: `Follow up: {name}`, 9:00 local time, 1 hour reminder.
- **Decision**: A follow-up from Jobs has no contact entry. The `contact_id` column on `people_follow_ups` becomes optional. Startup rebuilds that table once when the existing column still requires a value, copying every row.
- **Rationale**: The spec says adding a follow-up from Jobs does not log a contact, and the People rule of one open follow-up still applies. Keeping follow-up creation in People avoids a second copy of its rules.
- **Alternatives considered**: Logging a placeholder contact. That would add a contact the user did not make.

## Certification reminder

- **Decision**: Jobs keeps one setting: on or off, with a first date that must be today or later. Turning it on creates Calendar Reminder events titled `Certify for unemployment benefits` on the first date and every 14 days after it, through one year: 26 events. Each event is at 9:00 local time with one email reminder 1 hour before. The event notes include `https://myedd.edd.ca.gov/`, and the reminder email adds a `myEDD:` link line for these events.
- **Decision**: Turning it off deletes linked events that have not started and cancels their reminders. Events already past stay. Turning it on again, or changing the first date, replaces the upcoming linked events.
- **Decision**: Each event can be edited or deleted on Calendar like any other event. Deleting one removes only that date.
- **Rationale**: Calendar already shows events and sends reminder emails when the app is closed. A year of events covers a full benefit year without a repeating-event engine, which Calendar keeps out of scope.
- **Alternatives considered**: A general repeating-event feature, and a background job that adds one event at a time. The first adds scope to Calendar. The second adds moving parts for the same result.

## No EDD submission or advice

- **Decision**: Jobs makes no request to EDD. The only EDD link opens `https://myedd.edd.ca.gov/` in the user's browser. No text in Jobs suggests how to answer EDD questions, and Jobs makes no AI model call.
- **Rationale**: The spec forbids submitting to EDD and suggesting answers.

## Dependencies

- **Decision**: Add no package. Reuse FastAPI, SQLite, React, upload handling, Calendar events and reminders, People follow-up code, the shared Panel, Field, Button, and StatusMessage components, and `pypdf` for tests that read back the PDF.
- **Rationale**: The current stack covers every part of this feature.
