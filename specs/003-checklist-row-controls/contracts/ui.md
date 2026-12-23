# UI Contract: Checklist Row Controls

The first-week checklist datatable on `http://127.0.0.1:5173` gains row controls, a last-changed column, and a notes column.

## Columns

The table columns, in order, are:

1. **Task**
2. **Status**
3. **Last changed**
4. **Notes**
5. **Actions**

The entry row remains the first body row. Its Last changed, Notes, and Actions cells are empty.

## Remove

- Every custom task row shows a **Remove** button.
- The Remove button has a red background and white text.
- Default task rows have no Remove button.
- If the custom task is not done, Remove deletes the row.
- If the custom task is done, Remove stays clickable, does not delete the row, and shows `A done task cannot be removed`.

## Done status

- The status select still lists Not started, In progress, and Done.
- If the current status is Done and the user chooses In progress, the select remains Done and the page shows `A done task cannot be changed to in progress`.
- If the current status is Done and the user chooses Not started, the status becomes Not started.

## Restriction message

- Checklist feedback appears directly under the checklist heading and above the datatable.
- A restriction or error message uses dark red text on a pale amber background with a visible border.
- The message is readable without scrolling the checklist section when the heading is in view.

## Last changed

- Each task row shows the local calendar date of `updated_at`.
- The displayed value updates after a saved status change or note append.

## Notes

- Each task row lists saved notes from oldest to newest.
- The Notes cell contains a text input for a new note and an **Add note** button.
- Pressing Enter in that input, or choosing Add note, appends the note.
- After success, the note input is cleared.
- A blank note is not added and shows `Note is required`.
- If saving fails, the typed note stays in the input and an error is shown.
- Notes can be added when the task is done.
