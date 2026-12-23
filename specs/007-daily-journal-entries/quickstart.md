# Quickstart: Daily Journal Entries

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name
- Journals unlocked with the journal password

## Run

Start the existing backend and frontend the same way as before. No new dependencies are required.

## Validate

1. Open Journals. Confirm today's local date is shown. If today has no entry, the entry is blank.
2. Write in today's entry. Switch to another section and return. The writing is still there.
3. Refresh the page and unlock Journals again. The writing is still there.
4. Open an earlier saved date from the list of past dates. Change that entry and confirm the change is kept.
5. Choose an earlier date that has no entry and add an entry for that day.
6. Try to choose a future date. Confirm it cannot be used for a new entry.
7. Delete an entry. Confirm the confirmation appears. Cancel once and confirm the entry stays. Delete again and confirm it is removed.
8. Clear all text from an entry. Confirm that day's entry is deleted.
9. Leave Journals open past midnight. Confirm continued writing stays on the day it was started. Leave that view and confirm the new day's entry is shown.
10. Confirm existing journal text is still present under its existing date.

## Automated tests

Run the backend tests with pytest and the frontend tests with Vitest.
