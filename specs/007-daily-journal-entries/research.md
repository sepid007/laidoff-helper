# Research: Daily Journal Entries

## Local calendar date

- **Decision**: Use the browser's local calendar date for "today".
- **Rationale**: The spec requires each entry to follow the user's local date. The Journals section already computes today from the device's local year, month, and day.
- **Alternatives considered**: UTC dates, which can move the day boundary away from the user's local midnight.

## Automatic saving

- **Decision**: Save shortly after the user stops typing, and flush any pending text immediately when the user switches sections, locks journals, refreshes, or closes the page. Use a keepalive request on page close so the unlock token can still be sent.
- **Rationale**: The user should not need a separate save action. A short delay avoids a request for every keystroke. Keepalive keeps the request alive during refresh or close.
- **Alternatives considered**: Saving on every keystroke; a manual Save journal button, which does not meet automatic saving; sendBeacon, which cannot send the existing unlock header.

## Midnight while Journals stays open

- **Decision**: Remember the local date that was current when Journals was opened. Continued writing stays on that date. When Journals is opened again, use the current local date. Also offer a control that leaves the earlier day's open view and moves to the new day without deleting the earlier entry.
- **Rationale**: This matches the spec's midnight rule and the clarification that the user can leave the earlier day's view the next day and can still go back and add to earlier journals.
- **Alternatives considered**: Switching the open entry automatically at midnight, which would move text the user is still writing onto the new day.

## Future dates

- **Decision**: The Journals section does not allow choosing a future local date. The backend also rejects a new or updated entry dated after the user's local today. The client sends that local today with the save so the backend can compare against the user's date.
- **Rationale**: Both the interface and the saved data must refuse future dates. The local machine's clock is the user's clock, and sending the local date keeps that rule explicit.
- **Alternatives considered**: Interface-only blocking, which would still allow a future date to be saved if the request were sent directly.

## Deleting entries

- **Decision**: Add a delete action for today's entry and previous entries, with a confirmation. If the user clears all text, automatically delete that day's entry.
- **Rationale**: The clarification answers require confirmation for the delete action and treat cleared text as deletion.
- **Alternatives considered**: Keeping a blank saved entry after all text is cleared.

## Existing entries

- **Decision**: Keep every existing journal under its stored date. Existing journals already require a date. If a stored date is missing or invalid, assign the local date of its last save after journals are unlocked, because the encrypted text is tied to its date.
- **Rationale**: Existing text must be kept and assigned to a date.
- **Alternatives considered**: Rewriting all existing entries to today, which would lose their existing dates.

## Previous days without an entry

- **Decision**: Keep the list of saved past dates, and allow choosing an earlier date that has no entry yet.
- **Rationale**: Users must be able to add an entry for a previous day.
- **Alternatives considered**: Listing every calendar day, which is unnecessary.

## Encryption and word limit

- **Decision**: Keep the existing password protection and the 1,000-word limit.
- **Rationale**: The spec keeps both.
- **Alternatives considered**: None.
