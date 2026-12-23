# Research: Journal Sidebar Navigation

## Navigation

- **Decision**: Add a navigation bar with links to Profile, Termination files, First-week checklist, and Journals.
- **Rationale**: The user asked for a navigation bar so they can move to each section easily.
- **Alternatives considered**: Separate pages for each section. Rejected because the existing app is one page.

## Profile sidebar

- **Decision**: Show the profile as a sidebar. A Hide profile control hides it, and a Show profile control brings it back.
- **Rationale**: The user wants the profile to be a sidebar that can be hidden.
- **Alternatives considered**: Leaving the profile always visible. Rejected because the user asked to hide it.

## Termination files

- **Decision**: Make termination files a compact section. Keep upload, open, and delete.
- **Rationale**: The user wants termination files to take less space.
- **Alternatives considered**: Removing termination files. Rejected because existing behavior stays.

## Checklist after the first week

- **Decision**: Keep the first-week checklist on the page after the first week. Keep the existing checklist rules, including the done-task restrictions.
- **Rationale**: The checklist should remain available. Existing checklist restrictions were already specified and are not removed.
- **Alternatives considered**: Removing the done-task restrictions. Rejected because those restrictions remain part of existing checklist behavior.

## Journals

- **Decision**: Add a Journals section. One journal is kept for each calendar day, with at most 1,000 words. Skipped days are allowed.
- **Rationale**: The user wants up to 1,000 words of journaling each day and does not need to journal every day.
- **Alternatives considered**: Unlimited journal length. Rejected because the daily limit is 1,000 words.

## Journal password

- **Decision**: The user sets a journal password the first time journals are used. Journal text is encrypted with a key derived from that password using the Python standard library. The password itself is not stored. After unlock, the frontend keeps an in-memory unlock token. Locking clears that token. If the password is forgotten, saved journals stay locked. The user may erase journals and set a new password.
- **Rationale**: Journals must stay private without the password, and no new dependency is required.
- **Alternatives considered**: Storing journal text in plain text behind a password check. Rejected because a copy of the local data would still reveal the journals. Adding a new cryptography library. Rejected because the standard library is enough.

## Layout

- **Decision**: Keep the existing light page and shared components. Show only the navigation bar and the existing sections.
- **Rationale**: The user wants the page clean and clear.
- **Alternatives considered**: Adding more sections beyond journals. Not requested.
