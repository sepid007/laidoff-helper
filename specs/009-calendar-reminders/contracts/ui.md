# UI Contract: Calendar Email Reminders

Calendar is a nav link and shows only its own section. Each nav link shows only its own section. Calendar follows `docs/design/DESIGN.md`.

## Views

- Month, week, and list views are available.
- Month view is shown first.

## Events

- The user can create, edit, and delete events.
- Types are Reminder, Call, Interview, and Other.
- Every event has a title, date, time, time zone, and notes.
- A call also has a contact name and a phone number or link.
- An interview also has a company, role, interviewer, and a location or link.
- Deleting an event asks for confirmation.

## Reminders

- A new event defaults to a reminder 1 hour before.
- The user can choose reminders at the event time, 15 minutes before, 1 hour before, or 1 day before.
- Failed reminders are shown in Calendar.
- Send test email sends a test email to the profile email address.

## Profile

- Profile asks for an email address.
