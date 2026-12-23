# API Contract: Calendar Email Reminders

Base URL during local development: `http://127.0.0.1:8000`

Existing profile, file, checklist, and journal endpoints stay unchanged, except Profile also stores an email address.

## Profile

Profile accepts and returns `email`.

## `GET /api/events`

Returns saved calendar events and their reminders.

## `POST /api/events`

Creates an event. A new event gets a reminder 1 hour before unless the request chooses other reminders.

## `PUT /api/events/{id}`

Updates an event and reschedules its reminders.

## `DELETE /api/events/{id}`

Deletes an event and cancels its reminders.

## `POST /api/email/test`

Sends a test email to the saved profile email address.

- `200` when the test email is sent
- `400` when no profile email address is saved
- `502` when sending fails

## `GET /api/reminders/failed`

Returns reminders that failed to send.
