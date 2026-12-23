# Research: Redesign Page

## Visual direction

- **Decision**: Follow the reference images in `docs/design/`: a light gray page, white panels with subtle borders, sans-serif text, dark primary text, and a clean table.
- **Rationale**: `docs/design/DESIGN.md` is empty. The images in that directory are the available design reference.
- **Alternatives considered**: Keeping the current warm serif styling. Rejected because the page is being redesigned.

## Layout

- **Decision**: At 1440px, place the profile in a left column and the files and checklist in a wider right column. At 375px, stack those sections in one column. Keep the checklist table inside a horizontally scrollable panel so every column remains reachable.
- **Rationale**: The reference images use a side-by-side detail layout on wide screens. A stacked layout keeps the same controls usable on a narrow screen.
- **Alternatives considered**: Replacing the checklist table with cards. Rejected because the existing checklist remains a datatable.

## Shared components

- **Decision**: Add shared Panel, Button, Field, and StatusMessage components in the existing React app.
- **Rationale**: The constitution requires shared components, and these four cover the repeated page controls and states.
- **Alternatives considered**: A third-party UI kit. Rejected because no new dependency is needed.

## Contrast

- **Decision**: Use dark text `#111827` on white, muted text `#4b5563` on white, and white text on primary blue `#1d4ed8` and on the existing red Remove button `#b42318`.
- **Rationale**: These pairs meet WCAG AA contrast. The existing green note-entry border and red Remove button stay.
- **Alternatives considered**: Copying the lighter gray text from the reference images. Rejected because that lighter gray can fall below WCAG AA.

## Loading, empty, and error states

- **Decision**: Use one shared status message for loading, empty, error, and success notices. Show loading while profile, files, or checklist data is being retrieved. Show empty states when files or notes are absent. Show errors when a load or save fails, with a retry for a failed load.
- **Rationale**: The feature requires those states, and one shared message keeps them consistent.
- **Alternatives considered**: Leaving the current scattered messages unchanged. Rejected because loading and empty states are incomplete today.

## Current behavior

- **Decision**: Keep the existing API calls and user actions.
- **Rationale**: The feature requires all current behavior to remain.
- **Alternatives considered**: Changing checklist or profile behavior during the redesign. Rejected.
