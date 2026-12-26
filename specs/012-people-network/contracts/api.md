# API Contract: People Network

Base URL during local development: `http://127.0.0.1:8000`

Existing profile, file, checklist, journal, calendar, and money endpoints stay unchanged, except Calendar event update and delete also update a linked People follow-up. Every People endpoint requires a saved profile with a name. Dates are `YYYY-MM-DD`.

## `GET /api/people`

Returns saved people for the list. Each person includes name, company, email, phone, last contacted, how, result, and next follow-up.

Optional query values:

- `search`: keep people whose name or company contains this text, ignoring letter case
- `tab`: `all`, `today`, `overdue`, or `not_contacted`. The default is `all`.
- `sort`: `follow_up` sorts by next follow-up, soonest first, with people who have no open follow-up last. This is the default.

## `POST /api/people`

Saves a person. Name is required. Email, phone, company, how the user knows them, and notes are optional.

- `200` with the saved person
- `400` when the name is blank
- `409` when the email or phone already belongs to another person. The person is not saved.

## `GET /api/people/{id}`

Returns one person, that person's contacts newest first, and the open follow-up when there is one.

- `404` when the person is not saved

## `PUT /api/people/{id}`

Updates a person. The same name, duplicate, and optional-field rules apply.

- `200` with the saved person
- `400` when the name is blank
- `404` when the person is not saved
- `409` when the email or phone already belongs to another person. The person is not saved.

## `DELETE /api/people/{id}`

Deletes the person, that person's contacts, follow-ups, and linked Calendar events and reminders. The page asks for confirmation before calling this.

- `200` when deleted
- `404` when the person is not saved

## `POST /api/people/{id}/contacts`

Logs a contact. The date starts as today when omitted and cannot be after today. How and Result are required. Notes are optional. Follow up starts as No when omitted.

When Follow up is Yes, the request includes either a follow-up date or one quick choice: `3_days`, `1_week`, or `2_weeks`. Quick choices are counted from the contact date. The follow-up date must be today or later.

Saving the contact closes the person's open follow-up. Follow up Yes creates the new open follow-up and its Calendar event.

- `200` with the saved contact and the person's open follow-up, or no open follow-up
- `400` when a required field is missing, the contact date is after today, or the follow-up date is missing or before today
- `404` when the person is not saved

## `PUT /api/contacts/{id}`

Updates one saved contact. The date must be today or earlier. How and Result are required. The follow-up and Calendar reminder stay as they are.

- `200` with the saved contact
- `400` when a required field is missing or the date is after today
- `404` when the contact is not saved

## `DELETE /api/contacts/{id}`

Deletes the contact, that contact's follow-up, and the linked Calendar event and reminders.

- `200` when deleted
- `404` when the contact is not saved

## `POST /api/follow-ups/{id}/done`

Marks an open follow-up done, removes its Calendar event, and cancels its reminders.

- `200` when done
- `404` when the follow-up is not saved or is not open

## `PUT /api/follow-ups/{id}`

Moves an open follow-up to today or a later date. The Calendar event date changes and its reminders are rescheduled.

- `200` with the updated follow-up
- `400` when the date is before today
- `404` when the follow-up is not saved or is not open

## Calendar events linked to follow-ups

`GET /api/events` includes Calendar events created for open follow-ups.

`PUT /api/events/{id}` for a linked follow-up event updates the follow-up date, time, and reminder choices. A date before today returns `400` and changes neither the event nor the follow-up.

`DELETE /api/events/{id}` for a linked follow-up event closes the follow-up, removes the event, and cancels its reminders. The person and contact history stay. The page asks for confirmation before calling this.
