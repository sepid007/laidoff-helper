# UI Contract: Redesign Page

The LaidOff Helper page on `http://127.0.0.1:5173` keeps the profile, termination files, and first-week checklist.

## Layout

- At 1440px, the profile is in a left column and the termination files and checklist are in a wider right column.
- At 375px, the profile, termination files, and checklist stack in one column.
- The checklist remains a table. At 375px, the table can scroll sideways inside its panel so every column and control remains reachable.
- The page uses a light background, white panels, subtle borders, and sans-serif text.

## Shared controls

- Profile, files, and checklist reuse the same panel, button, field, and status-message controls.
- Primary actions use blue. Remove stays red.
- The note entry keeps a white background and a green border.
- Text and controls meet WCAG AA contrast.

## Loading

- Before the profile is known, the page shows `Loading...`.
- While files or checklist tasks are being retrieved, that section shows a loading state.
- While a save, upload, or checklist action is in progress, that action shows that it is in progress.

## Empty

- Before a profile is saved, the page says `Save a profile with your name first.`
- When no termination files exist, files shows `No files uploaded yet.`
- When a checklist task has no notes, that notes area says `No notes yet.`
- When the checklist has no tasks, the checklist says `No tasks yet.`

## Error

- A failed load or save shows an error state in the affected section.
- A failed load offers a way to try again.
- A failed save keeps the last saved information.

## Behavior

- Existing profile, file, and checklist actions stay the same.
- Enter still adds a checklist task and saves a note.
- No Add note button and no Undo button are shown.
