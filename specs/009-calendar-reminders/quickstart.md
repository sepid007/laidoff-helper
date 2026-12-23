# Quickstart: Calendar Email Reminders

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name and an email address
- `RESEND_API_KEY` in the local `.env` file

## Run

Start the existing backend and frontend. The backend keeps running after the page is closed, and its reminder job checks every minute.

## Validate

1. Save an email address in Profile.
2. Open Calendar. Confirm only Calendar is shown, and month view appears first.
3. Switch to week view and list view.
4. Create a Reminder, a Call, an Interview, and an Other event.
5. Confirm a new event has a reminder 1 hour before.
6. Choose Send test email and confirm the test email arrives at the profile address.
7. Edit an event and confirm its reminder moves with the new time.
8. Delete an event, cancel once, then confirm. Confirm the event is removed only after confirmation.
9. Close the page, leave the local backend running, and confirm a due reminder is still sent.
10. Confirm a reminder email shows the title, time with time zone, and event link, and does not show the notes.
11. Confirm a failed reminder is shown in Calendar.

## Automated tests

Run the backend tests with pytest and the frontend tests with Vitest. Email sending in automated tests uses a fake sender and does not need a real API key.
