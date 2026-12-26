# API Contract: Jobs and EDD Record

Base URL during local development: `http://127.0.0.1:8000`

Every Jobs endpoint requires a saved profile with a name. Without one, it returns `403`. Dates are `YYYY-MM-DD`. Existing endpoints stay unchanged, except for the People follow-up addition and the certification reminder email line described below.

Statuses are `Saved`, `Applied`, `Interview`, `Offer`, `Rejected`, and `No response`.

## Applications

### `GET /api/jobs/applications`

Returns saved applications, newest date applied first, then Saved applications by newest save. Each item includes company, position, status, date applied, type of work, and resume version name.

### `POST /api/jobs/applications`

Saves an application. Company and position are required. Status defaults to Saved. When the status is not Saved, `applied_on` defaults to today. When the status is Saved, `applied_on` is empty. The first status change is saved with the application.

- `201` with the saved application
- `400` when company or position is blank, the status is not valid, `applied_on` is after today, or the resume version is not saved
- `409` when another application has the same company and position. Nothing is saved.

### `GET /api/jobs/applications/{id}`

Returns one application with its full description, status history newest first, its resume version, and People whose company matches. Each matching person includes name, email, phone, and the open follow-up date when there is one.

- `404` when the application is not saved

### `PUT /api/jobs/applications/{id}`

Updates application fields, including `applied_on` and the resume version. It does not change the status. Editing `applied_on` also moves the start status change to that date. The same field and duplicate rules apply. `applied_on` cannot be cleared after the application has left Saved.

- `200` with the saved application
- `400`, `404`, or `409` as above

### `POST /api/jobs/applications/{id}/status`

Adds a status change. Body: `status` and `changed_on`. `changed_on` defaults to today. When the application first leaves Saved, `applied_on` is set to `changed_on`, and the change becomes the start change.

- `200` with the application and its status history
- `400` when the status is not valid, is the same as the current status, or `changed_on` is after today
- `404` when the application is not saved

### `DELETE /api/jobs/applications/{id}`

Deletes a Saved application and its status history.

- `200` when deleted
- `404` when the application is not saved
- `409` when the current status is not Saved. The message says applications on the EDD record cannot be deleted.

## Resumes

### `GET /api/jobs/resumes`

Returns resume versions, newest upload first, with which one is main and how many applications use each.

### `POST /api/jobs/resumes`

Uploads one resume version as multipart form data. It uses the same file types and 10 MB limit as termination files. The first version becomes main.

- `201` with the saved version
- `400` when the file type is not allowed, or the file is empty or larger than 10 MB

### `GET /api/jobs/resumes/{id}`

Downloads the saved file.

### `POST /api/jobs/resumes/{id}/main`

Makes this version main and clears main from the others.

### `DELETE /api/jobs/resumes/{id}`

Deletes an unused version and its file.

- `200` when deleted
- `404` when the version is not saved
- `409` when one or more applications use it. The response lists each application's company and position.

## Work-search activities

### `POST /api/jobs/activities`, `PUT /api/jobs/activities/{id}`, `DELETE /api/jobs/activities/{id}`

Add, edit, or delete a hand-entered activity. The date is required. Company, company address, person contacted, type of work, and result are optional.

- `400` when the date is missing or not valid
- `404` when the activity is not saved

## EDD record

### `GET /api/jobs/edd`

Returns weeks from the earliest row's week through the current week, newest first. Each week has `week_start` (Sunday), `week_end` (Saturday), and rows. Each row has date, company, company address, person contacted, type of work, result, missing fields, and its source application or activity. Applications whose current status is Saved are left out. A week with no rows has an empty row list.

### `GET /api/jobs/edd/export.csv?weeks=YYYY-MM-DD&weeks=YYYY-MM-DD`

Returns a CSV download of the chosen weeks. Each `weeks` value is a week's Sunday. Columns: Week, Date, Company, Company address, Person contacted, Type of work, Result, Missing fields.

- `400` when no week is chosen or a value is not a Sunday

### `GET /api/jobs/edd/export.pdf?weeks=YYYY-MM-DD&weeks=YYYY-MM-DD`

Returns a PDF download of the same rows. Each chosen week has a heading. Missing fields print as `Missing`.

- `400` as for CSV

Neither export includes jobs whose current status is Saved.

## Certification reminder

### `GET /api/jobs/certification`

Returns whether the reminder is on, the first date, the upcoming reminder dates, and the myEDD link `https://myedd.edd.ca.gov/`.

### `PUT /api/jobs/certification`

Body: `enabled` and, when turning on, `first_on`. Turning on creates Calendar Reminder events on `first_on` and every 14 days after it, 26 in total, at 9:00 local time with a 1 hour email reminder. Turning on again or changing the date replaces the upcoming events. Turning off deletes linked events that have not started and cancels their reminders.

- `200` with the saved setting
- `400` when turning on without a date, or with a date before today

Reminder emails for these events include a line `myEDD: https://myedd.edd.ca.gov/`.

## People follow-up from Jobs

### `POST /api/people/{id}/follow-ups`

Adds an open follow-up without logging a contact. Body: `follow_up_on`, or `follow_up_choice` of `3_days`, `1_week`, or `2_weeks` counted from today. Creates the usual People Calendar reminder.

- `200` with the open follow-up
- `400` when the date is missing or before today
- `404` when the person is not saved
- `409` when the person already has an open follow-up. The response includes that follow-up.

## Not provided

No endpoint sends data to EDD, logs in to EDD, or suggests answers to EDD questions.
