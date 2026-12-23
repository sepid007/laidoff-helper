# Research: Note Enter Save

## Enter saves a note

- **Decision**: Keep the existing Enter handler on the note input and remove the Add note button.
- **Rationale**: Pressing Enter in the note input already appends the note. Removing the button leaves Enter as the only save action for a note.
- **Alternatives considered**: Adding a new keyboard path or a new note endpoint. Neither is needed because the current handler already saves on Enter.

## Green note entry

- **Decision**: Give the remaining note input a white background (`#ffffff`), a darker green border (`#1f7a3a`), dark typed text (`#1d2433`), and a darker green placeholder (`#1f7a3a`).
- **Rationale**: The Add note button is removed, so the remaining note entry is the control that receives the green color. The user later asked for the note-entry background to be white. The green border remains, and dark text stays readable.
- **Alternatives considered**: Keeping the Add note button and coloring that button green. Rejected because the user asked to remove that button. Coloring saved notes green was also rejected because the request names the Add note control, not notes already saved.

## Placeholder

- **Decision**: Change the note placeholder from `Add a note` to `Add a note and press Enter`.
- **Rationale**: After the button is gone, the placeholder tells the user that Enter saves the note, matching the top task entry.
- **Alternatives considered**: Leaving `Add a note`. That is still understandable, but it does not say how to save.

## Undo

- **Decision**: Do not add an Undo button.
- **Rationale**: The user withdrew that request. The Actions column stays as it is.
- **Alternatives considered**: Adding a blue Undo button beside Remove. Withdrawn by the user.

## Backend

- **Decision**: Reuse `POST /api/checklist/tasks/{id}/notes` without changes.
- **Rationale**: Enter already calls that endpoint, and stored notes do not change.
- **Alternatives considered**: A new save path. Unnecessary.

## Testing the green color

- **Decision**: In Vitest, confirm the note input exists and inspect the checklist stylesheet for the green note-input rule. Also confirm no button labeled Add note is rendered.
- **Rationale**: The existing Remove test checks a style class. Reading the stylesheet confirms the actual green colors even when the test environment does not paint the page.
- **Alternatives considered**: Relying only on a manual browser check. Automated tests are required for every feature.
