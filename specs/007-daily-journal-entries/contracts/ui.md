# UI Contract: Daily Journal Entries

The Journals section remains password protected. Each nav link shows only its own section.

## Today's entry

- Opening Journals shows today's local date.
- If today has no saved entry, the entry is blank.
- If today already has an entry, that saved text is shown and can be edited.
- Writing saves automatically.

## Past dates

- A list of past dates opens earlier saved entries.
- The user can choose an earlier date that has no entry and add one.
- Future dates cannot be chosen for writing.

## Midnight

- If Journals stays open past midnight, the current text stays under the day on which that entry was started.
- The next time Journals is opened, it shows the new day's entry.
- While the earlier day's entry is still open after midnight, the user can leave that view and move on to the new day.
- Leaving that view does not delete the earlier entry.

## Update and delete

- The user can update today's entry and previous entries.
- The user can delete today's entry or a previous entry after confirming.
- Clearing all text deletes that day's entry.
- If an automatic save fails, a visible message says the entry was not saved and the text stays in the entry.

## Existing behavior

- The 1,000-word limit remains.
- Journal password protection remains.
- Loading, empty, and error states remain.
