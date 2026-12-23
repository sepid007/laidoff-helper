# Data Model: Calendar Email Reminders

## Profile Email Address

| Field | Meaning |
| --- | --- |
| email | The user's email address. For now, saving it treats it as verified. |

## Calendar Event

| Field | Meaning |
| --- | --- |
| id | Unique event id. |
| event_type | Reminder, Call, Interview, or Other. |
| title | Event title. |
| starts_at_utc | Event start time stored in UTC. |
| time_zone | The user's time zone for this event. |
| notes | Private notes. Not included in reminder emails. |
| contact_name | Required for a call. |
| contact_phone_or_link | Phone number or link for a call. |
| company | Required for an interview. |
| role | Required for an interview. |
| interviewer | Required for an interview. |
| location_or_link | Location or link for an interview. |

## Email Reminder

| Field | Meaning |
| --- | --- |
| id | Unique reminder id. |
| event_id | The event this reminder belongs to. |
| offset | At the event time, 15 minutes before, 1 hour before, or 1 day before. |
| send_at_utc | When the reminder should be sent, stored in UTC. |
| status | Pending, sent, failed, or canceled. |
| sent_at | When the reminder was sent. Empty until it is sent. |

## Validation

- Every event has a title, date, time, and time zone.
- A call has a contact name and a phone number or link.
- An interview has a company, role, interviewer, and a location or link.
- A new event defaults to one reminder 1 hour before.
- A reminder is sent only to the saved profile email address.
- A sent reminder is not sent again.
- Editing an event updates `Email Reminder.send_at_utc`.
- Deleting an event cancels its reminders.
- A missed reminder is sent only if the event has not started.

## State

- **Pending**: The reminder is scheduled.
- **Sent**: The reminder was sent and will not be sent again.
- **Failed**: Sending failed. The app shows the failure and retries.
- **Canceled**: The event was deleted or the reminder was removed.
