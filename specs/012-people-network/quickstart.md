# Quickstart: People Network

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name
- For a follow-up reminder email, a saved profile email address and the existing local email setup. The follow-up still appears on Calendar without that address.

## Run

Start the existing backend and frontend, then choose People.

## Validate

1. Choose People. Confirm only the People section is shown.
2. Add a person with only a name. Confirm the person appears in the list. See [data-model.md](./data-model.md) for the saved fields and [contracts/ui.md](./contracts/ui.md) for the page behavior.
3. Add a second person with the same email or phone. Confirm the warning and confirm the second person is not saved.
4. Open a saved email and a saved phone. Confirm the page offers the email app and the phone app.
5. Log two contacts for one person on different dates. Confirm both remain, newest first. Confirm How and Result are required, and confirm Follow up starts as No.
6. Log a contact dated several days ago and choose 3 days. Confirm the contact is not saved when that follow-up date is before today. Choose a follow-up date of today or later and confirm it is saved.
7. Confirm the open follow-up appears on Calendar at 9:00 with a reminder 1 hour before. Change the reminder time on Calendar and confirm the new choice is kept.
8. Log another contact for the same person. Confirm the earlier follow-up is closed and only one open follow-up remains.
9. Edit a saved contact. Confirm its follow-up and Calendar reminder stay unchanged. Delete a contact and confirm its follow-up and Calendar reminder are removed.
10. Mark a follow-up done, and separately move another follow-up to a later date. Confirm the list and Calendar match.
11. Search by part of a name and part of a company. Sort by follow-up date. Open Follow up today, Overdue, and Not contacted yet, and confirm each tab shows only the matching people.
12. Delete a person. Confirm the page asks first. Cancel once and confirm the person stays. Confirm the delete and check that the history, follow-ups, and Calendar entries are gone.
13. Confirm People shows an empty state, a loading state, and an error state, and stays usable at 375px and 1440px.

## Automated tests

Run the backend tests with pytest. Include duplicate email and phone blocking, required How and Result, a past follow-up date rejection, newest-first history, one open follow-up, contact edit leaving the follow-up unchanged, contact delete removing the follow-up and Calendar reminder, tab filters, and Calendar date or reminder changes updating the follow-up.

Run the frontend tests with Vitest. Include exclusive People navigation, list columns, search, tabs, empty/loading/error states, duplicate warning display, delete confirmation, and email or phone links.
