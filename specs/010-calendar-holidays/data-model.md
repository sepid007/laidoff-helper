# Data Model: Calendar Holidays

Federal holidays are calculated for display. They are not stored with the user's calendar events.

## Federal Holiday

| Field | Meaning |
| --- | --- |
| name | The holiday name shown on the calendar. |
| date | The calendar date, as year, month, and day. |
| kind | `official` for the holiday date, or `observed` when a weekend holiday is observed on a nearby weekday. |

## Display rules

- The 11 holidays are New Year's Day, Birthday of Martin Luther King, Jr., Washington's Birthday, Memorial Day, Juneteenth National Independence Day, Independence Day, Labor Day, Columbus Day, Veterans Day, Thanksgiving Day, and Christmas Day.
- An official holiday uses its name as shown above.
- An observed day uses the same name followed by `(observed)`.
- If the official date is Saturday, the observed day is the Friday before.
- If the official date is Sunday, the observed day is the Monday after.
- If the official date is a weekday, there is no separate observed day.
- New Year's Day observed on a Friday can fall on December 31 of the previous year.

## Relationships

- A federal holiday is not a calendar event.
- A federal holiday has no email reminder.
- A user event can fall on the same date as a holiday. Both are shown.
