# Research: People Network

## Where People rules are enforced

- **Decision**: Enforce person, contact, duplicate, and follow-up rules in backend Python. The frontend saves records and displays the returned list, history, and follow-ups. pytest covers those rules.
- **Rationale**: Duplicate blocking, one open follow-up, and Calendar sync must stay correct even if the page is refreshed. One backend rule set keeps the list, history, and Calendar consistent.
- **Alternatives considered**: Checking duplicates and follow-up dates only in the browser. A browser-only check could save a duplicate or a past follow-up if the page and saved data disagree.

## Duplicate email and phone

- **Decision**: Before saving a person, compare the trimmed email without regard to letter case, and compare the phone after removing spaces, dashes, and parentheses. An empty email or phone is ignored. The person's own saved email and phone are ignored when editing. If another person already has that email or phone, return a warning and do not save.
- **Rationale**: The clarified rule blocks the save, and the spec assumptions define the comparison. Ignoring a person's own values lets the user edit other fields without a false warning.
- **Alternatives considered**: Warning and still saving, and requiring an exact character-for-character match. Saving anyway would break the clarified block. Exact matching would miss the same phone written with different punctuation.

## Contact dates and newest history

- **Decision**: Today's date is the local date of the computer running the app. A contact date may be today or earlier. History is ordered by contact date, newest first. When two contacts share a date, the more recently saved contact comes first. Last contacted, how, and result on the list come from that newest remaining contact.
- **Rationale**: The spec forbids future contact dates and asks for newest-first history. A same-day tie needs one stable order so the list and history agree.
- **Alternatives considered**: Ordering only by save time, and treating the earliest saved contact on a date as newest. Save-time order would put a backdated contact above a later contact date. Earliest-saved order would hide the contact the user just added for that date.

## Follow-up dates

- **Decision**: A follow-up date is required when Follow up is Yes. Quick choices are 3, 7, or 14 days after the contact date. A follow-up date must be today or later when it is saved, moved, or edited in People or on Calendar. Follow up starts as No. Saving with No closes any open follow-up and creates no new one. A saved open follow-up becomes overdue only after its date has passed.
- **Rationale**: These are the clarified rules. Counting from the contact date can produce a past date, and that save is rejected.
- **Alternatives considered**: Counting quick choices from today, and saving a past follow-up as overdue. Both were rejected during clarification.

## One open follow-up

- **Decision**: Each person has at most one open follow-up. Logging any new contact closes the open follow-up first. If the new contact asks for a follow-up, that new follow-up becomes the only open one. The closed follow-up stays linked to the contact that created it, so deleting that contact can still remove it. Marking a follow-up done closes it without adding a contact.
- **Rationale**: The spec allows only one open follow-up, and deleting a contact must also delete that contact's follow-up even if a later contact already closed it.
- **Alternatives considered**: Keeping only the open follow-up and discarding closed ones. That would leave no follow-up record to delete when the original contact is deleted later.

## Editing and deleting a contact

- **Decision**: Any saved contact can be edited or deleted. Editing updates only that contact, including its date, How, Result, notes, and saved Follow up answer. It does not create, close, move, or reschedule a follow-up. Deleting a contact deletes that contact, its follow-up, and the linked Calendar event and reminders. A follow-up that belongs to a different contact stays.
- **Rationale**: This is the clarified edit and delete rule.
- **Alternatives considered**: Locking contacts dated before today, and asking whether an edit should also update the follow-up. Both were rejected during clarification.

## Calendar link

- **Decision**: An open follow-up creates one Calendar event of type Reminder. The title is `Follow up: ` plus the person's name. The event uses the follow-up date, 9:00, and the computer's local time zone. A new follow-up gets one reminder 1 hour before. The user can change the date, time, and reminder choices on Calendar. Reminder choices stay at the event time, 15 minutes before, 1 hour before, or 1 day before. A Calendar date before today is rejected. Deleting the Calendar event asks for confirmation, then closes the follow-up and keeps the person and history.
- **Rationale**: Calendar events already require a title, date, time, and time zone, and they already send the email reminders the spec asks follow-ups to use. A Reminder event fits a follow-up without adding a new event type.
- **Alternatives considered**: Storing follow-ups only in People and drawing them on Calendar without events, and creating a Call event. Drawing without events would skip the existing reminder sender. A Call event would require a phone number or link the follow-up does not have.

## List search, sort, and tabs

- **Decision**: The People list returns each person's name, company, email, phone, last contacted, how, result, and next follow-up. Search keeps people whose name or company contains the text, ignoring letter case. Follow up today keeps an open follow-up dated today. Overdue keeps an open follow-up dated before today. Not contacted yet keeps people with no remaining contact. All keeps every saved person. The list starts on All, sorted by follow-up date, soonest first, with people who have no open follow-up after them.
- **Rationale**: The spec asks for those list fields, search, sort, and tabs. Returning the derived list fields from the backend lets pytest check the same values the page shows.
- **Alternatives considered**: Filtering only in the browser. That would leave the tab rules untested by the backend tests that already own the saved records.

## Email and phone links

- **Decision**: The People page shows a saved email as a link that opens the user's email app, and a saved phone as a link that opens the user's phone app. The app does not send the message or place the call.
- **Rationale**: The spec asks the click to open those apps, and it excludes sending messages from the app.
- **Alternatives considered**: Copying the email or phone, and sending from the app. Copying would not open the app. Sending is out of scope.

## Dependencies

- **Decision**: Add no library. Reuse SQLite, FastAPI, React, the existing Calendar event and reminder code, and the shared panel, field, button, and status components.
- **Rationale**: The current stack already stores records, shows exclusive sections, and sends Calendar reminders.
- **Alternatives considered**: A contacts library or a separate reminder sender. Both would add scope the feature does not need.
