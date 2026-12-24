# Research: Calendar Holidays

## Where holidays are kept

- **Decision**: Calculate United States federal holidays in the Calendar page from date rules. Do not save them in the database, and do not add a new API.
- **Rationale**: Holidays are display-only. They must not be edited, deleted, or sent as email reminders. The dates follow fixed United States rules, so the page can show them for any year the user opens.
- **Alternatives considered**: Saving holidays as calendar events, and loading them from a holiday service. Both would mix holidays with the user's events or add a dependency this local app does not need.

## Holiday dates

- **Decision**: Show these 11 holidays: New Year's Day, Birthday of Martin Luther King, Jr., Washington's Birthday, Memorial Day, Juneteenth National Independence Day, Independence Day, Labor Day, Columbus Day, Veterans Day, Thanksgiving Day, and Christmas Day. Use the official date. If that date is a Saturday, also show the Friday before and label it observed. If that date is a Sunday, also show the Monday after and label it observed.
- **Rationale**: These are the nationwide federal holidays named in the spec. Federal offices observe a weekend holiday on the nearby weekday, and the spec asks to show that observed day as well.
- **Alternatives considered**: Showing only the official date, and adding Inauguration Day. Inauguration Day is not a nationwide federal holiday every year.

## How holidays appear

- **Decision**: Show each holiday as a named, all-day item on the existing calendar, in month, week, and list views. Color the holiday day and the holiday name with light pink `#F8D0DC`, and keep the name text near-black `#1F2024`.
- **Rationale**: The calendar already shows events in those three views. A named item meets the requirement to specify the holiday, and light pink makes the day easy to spot. Near-black text on `#F8D0DC` has a contrast of about 11.7:1, which meets WCAG AA.
- **Alternatives considered**: Coloring only the day number, and using a darker pink. The day number alone would not show the holiday name. A darker pink would be less light than the user asked for.

## Weekend headers

- **Decision**: Color the Saturday and Sunday headers in month view and week view light green `#C8E6C9`. Leave Monday through Friday headers unchanged. Keep header text near-black `#1F2024`.
- **Rationale**: The user asked to change only the Saturday and Sunday header color. Near-black text on `#C8E6C9` has a contrast of about 12.1:1. List view has date headers rather than Saturday and Sunday column headers, so the green header change applies to month and week views.
- **Alternatives considered**: Coloring the whole weekend column, and coloring list-view date rows. The user asked for the header color, not the whole weekend.

## Editing and reminders

- **Decision**: A click on a holiday does not open the event form. Holidays are not sent to the event API and do not create reminders.
- **Rationale**: The spec says a holiday cannot be edited or deleted as a user event, and a holiday must not send an email reminder.
- **Alternatives considered**: Opening a read-only holiday detail. That is more than this feature asks for.
