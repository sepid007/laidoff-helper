# Quickstart: Jobs and EDD Record

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name
- At least one person in People with a company
- For certification reminder email, a saved profile email address and the existing local email setup. The reminders still appear on Calendar without it.

No new package is needed.

## Run

Restart the backend so the Jobs routes and the People follow-up table update load. Start the frontend, then choose Jobs.

## Validate

1. Choose Jobs. Confirm only Jobs is shown, with the Applications, Resumes, and EDD record tabs. See [contracts/ui.md](./contracts/ui.md).
2. Add an application with status Saved. Confirm it has no date applied. Change its status to Applied and confirm date applied becomes that change date.
3. Add an application with status Applied. Confirm date applied starts as today. Paste a long job description and confirm it opens in full later.
4. Add another application with the same company and position in different letter case. Confirm the warning and that it is not saved.
5. Change a status with an earlier change date. Confirm the history shows both changes with dates, newest first. Try a future date and confirm it is rejected.
6. Open an application whose company matches a saved person. Confirm the person is listed. Add a follow-up and confirm it appears in People and on Calendar at 9:00. Use the button again and confirm no second follow-up is created.
7. Upload two resume versions. Confirm the first is main, then make the second main. Record a version on an application. Try to delete that version and confirm the page lists the application and keeps the file.
8. Try to delete an Applied application and confirm it is blocked. Delete a Saved application after confirming.
9. Open EDD record. Confirm weeks run Sunday through Saturday. Confirm an application appears in its date-applied week, and again in a later week after a status change dated in that week. Confirm the earlier week keeps its earlier status. See [data-model.md](./data-model.md) for the row rules.
10. Add a hand-entered activity with an empty address. Confirm it appears in its week with a Missing flag.
11. Choose two weeks and export CSV and PDF. Confirm both contain the chosen rows, leave out Saved jobs, and mark missing fields.
12. Turn on the certification reminder with a first date. Confirm Calendar shows reminders every 14 days with the myEDD link. Turn it off and confirm the upcoming reminders are gone.
13. Confirm Jobs shows loading, empty, and error states, and stays usable at 375px and 1440px.

## Automated tests

Run backend tests with pytest from the repository root. Cover duplicate blocking, date applied rules, status history dates, delete blocking, resume main and blocked delete, People matching and follow-up from Jobs, the `people_follow_ups` table update with existing rows, EDD week rows from [data-model.md](./data-model.md), CSV and PDF content, and certification reminder events and email text.

Run frontend tests with Vitest from `frontend/`. Cover exclusive Jobs navigation, the three tabs, application form rules, duplicate warning display, status history, People at this company, resume actions, EDD weeks with Missing flags, export buttons, certification reminder controls, and empty, loading, and error states.
