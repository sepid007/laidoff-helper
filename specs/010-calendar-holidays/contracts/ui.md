# UI Contract: Calendar Holidays

Calendar keeps its existing month, week, and list views. Holidays and weekend headers are added on top of that view.

## Holidays

- Month, week, and list views show United States federal holidays for the dates in view.
- Each holiday shows its name.
- Holiday days and holiday names use light pink `#F8D0DC`.
- Holiday name text is near-black `#1F2024`.
- A day with no holiday is not shown in light pink.
- An observed weekday is labeled with the holiday name and `(observed)`.
- Clicking a holiday does not open the event form.
- A user event on a holiday stays visible and keeps its own appearance.
- When there are no user events, Calendar can still say `No events yet.` Holidays still appear on the calendar.

## Weekend headers

- In month view and week view, the Saturday and Sunday headers use light green `#C8E6C9`.
- Saturday and Sunday header text is near-black `#1F2024`.
- Monday through Friday headers keep their current color.
- List view does not gain Saturday and Sunday column headers.

## Unchanged behavior

- The user can still create, edit, and delete their own events.
- Email reminders still apply only to the user's events.
- Calendar still shows only its own section.
- The page remains usable at 375px and 1440px.
