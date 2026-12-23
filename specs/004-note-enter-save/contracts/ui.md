# UI Contract: Note Enter Save

The first-week checklist on `http://127.0.0.1:5173` keeps its columns: Task, Status, Last changed, Notes, and Actions.

## Notes

- Each task row lists saved notes from oldest to newest.
- The Notes cell contains one text input for a new note.
- The Notes cell does not contain an **Add note** button.
- The note input placeholder is `Add a note and press Enter`.
- The note input has a white background (`#ffffff`) and a darker green border (`#1f7a3a`).
- Typed note text stays dark (`#1d2433`). The placeholder is darker green (`#1f7a3a`).
- Pressing Enter in that input appends the note to that row.
- After success, the note input is cleared.
- A blank note is not added and shows `Note is required`.
- If saving fails, the typed note stays in the input and an error is shown.
- Notes can be added when the task is done.
- Saved notes keep their current appearance.

## Actions

- The Actions column is unchanged.
- Custom task rows still show the red **Remove** button.
- Default task rows still have no Remove button.
- No Undo button is shown.
