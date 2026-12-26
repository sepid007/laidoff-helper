# UI Contract: People Network

People is a nav link after Money and shows only its own section. Each nav link shows only its own section. People follows `docs/design/DESIGN.md` and reuses the shared panel, field, button, and status components.

## People list

- The list shows name, company, last contacted, how, result, and next follow-up.
- The user can search by name or company.
- The user can sort by follow-up date.
- Tabs are All, Follow up today, Overdue, and Not contacted yet.
- The list starts on All, sorted by follow-up date.
- A saved email opens the user's email app. A saved phone opens the user's phone app.

## Person

- The user can add, edit, and delete a person.
- Name is required. Email, phone, company, how the user knows them, and notes are optional.
- If the email or phone already belongs to another person, the page shows a warning and does not save.
- Deleting a person asks for confirmation and says that history and follow-ups will also be deleted.

## Contact history

- Each person has a contact log. History is shown newest first.
- Log contact starts the date as today. The date can be changed and cannot be in the future.
- How and Result are required. Notes are optional.
- Follow up starts as No.
- If Follow up is Yes, the user chooses 3 days, 1 week, 2 weeks, or a date. A follow-up date before today is rejected.
- Any saved contact can be edited or deleted.
- Editing a contact changes only that contact.
- Deleting a contact also removes that contact's follow-up and Calendar reminder.

## Follow-ups

- The user can mark an open follow-up done or move its date to today or a later date.
- An open follow-up appears on Calendar and uses Calendar email reminders.
- On Calendar, the user can change the follow-up date, time, and reminder choices.
- Deleting a follow-up on Calendar asks for confirmation, then closes the follow-up. The person and history stay.

## States

- While People is loading, the page shows that it is loading.
- When no people are saved, the page says there are no people yet.
- When a search or tab matches no one, the page says no people match.
- When a load or save fails, the page shows an error.
- People stays usable at 375px and 1440px.
