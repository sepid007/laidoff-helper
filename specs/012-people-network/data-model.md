# Data Model: People Network

## Person

| Field | Meaning |
| --- | --- |
| id | Unique person id. |
| name | Required name, saved without leading or trailing spaces. |
| email | Optional email. |
| phone | Optional phone. |
| company | Optional company. |
| how_known | Optional note on how the user knows this person. |
| notes | Optional notes. |
| created_at | When the person was saved. |
| updated_at | When the person was last edited. |

## Contact Entry

| Field | Meaning |
| --- | --- |
| id | Unique contact id. |
| person_id | The person this contact belongs to. |
| contacted_on | Contact date, today or earlier. |
| how | Email, Phone call, Text, LinkedIn, In person, Video call, or Other. |
| result | No reply yet, Replied, Meeting scheduled, Referred me, Not able to help, or Other. |
| notes | Optional contact notes. |
| follow_up_requested | Whether this contact was saved with Follow up Yes. |
| created_at | When the contact was saved. Used to order contacts that share a date. |
| updated_at | When the contact was last edited. |

## Follow-up

| Field | Meaning |
| --- | --- |
| id | Unique follow-up id. |
| person_id | The person this follow-up belongs to. |
| contact_id | The contact that created this follow-up. |
| follow_up_on | Follow-up date. Must be today or later when saved or changed. |
| status | Open, closed, or done. |
| event_id | The Calendar event for an open follow-up. Empty after the follow-up is closed, done, or deleted. |
| created_at | When the follow-up was saved. |
| updated_at | When the follow-up was last changed. |

## Calendar Follow-up

An open follow-up uses one existing Calendar event and its email reminders.

| Field | Meaning |
| --- | --- |
| event id | The linked Calendar event. |
| event type | Reminder. |
| title | `Follow up: ` plus the person's name. |
| date | The follow-up date. |
| time | 9:00 when the follow-up is created. The user can change it on Calendar. |
| time zone | The computer's local time zone. |
| reminders | Starts with 1 hour before. The user can change these on Calendar. |

## List values

These are read from saved records. They are not stored separately.

| Value | Meaning |
| --- | --- |
| last contacted | Date of the newest remaining contact. Empty when the person has no contact. |
| how | How from that newest contact. Empty when there is no contact. |
| result | Result from that newest contact. Empty when there is no contact. |
| next follow-up | Date of the open follow-up. Empty when there is none. |

## Relationships

- One person has many contact entries.
- One contact entry has at most one follow-up.
- One person has at most one open follow-up.
- One open follow-up has one Calendar event.
- Deleting a person deletes that person's contacts, follow-ups, and linked Calendar events and reminders.
- Deleting a contact deletes that contact's follow-up and linked Calendar event and reminders.

## Validation

- A person name cannot be blank.
- A non-empty email or phone cannot match another person. Email comparison ignores letter case and surrounding spaces. Phone comparison ignores spaces, dashes, and parentheses.
- How and Result are required on every saved contact.
- A contact date cannot be after today.
- Follow up starts as No on a new contact.
- Follow up Yes requires a follow-up date of today or later.
- Quick follow-up choices are 3, 7, or 14 days after the contact date.
- A follow-up date before today is rejected when saved, moved, or edited.
- Editing a contact does not change its follow-up or Calendar reminder.

## State

- **Open**: The follow-up is the person's current next follow-up and appears on the Calendar.
- **Closed**: A later contact closed it. It no longer appears on the Calendar.
- **Done**: The user marked it done, or deleted its Calendar event. It no longer appears on the Calendar.

Logging a new contact changes the person's open follow-up to Closed. Marking a follow-up done, or deleting its Calendar event, changes it to Done. Deleting the contact, or deleting the person, removes the follow-up.
