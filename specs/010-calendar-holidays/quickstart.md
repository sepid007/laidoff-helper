# Quickstart: Calendar Holidays

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`

## Run

Start the existing backend and frontend, then open Calendar.

## Validate

1. Open Calendar in month view for December 2026. Confirm Christmas Day is shown on December 25 with its name and in light pink.
2. Confirm Saturday and Sunday headers are light green, and Monday through Friday headers are not.
3. Switch to week view. Confirm the same weekend header colors, and confirm a holiday in that week is shown in light pink.
4. Switch to list view. Confirm the holiday name is shown in light pink.
5. Move to July 2026. Independence Day is Saturday, July 4. Confirm July 4 shows Independence Day, and Friday, July 3 shows Independence Day (observed), both in light pink.
6. Click a holiday. Confirm the event form does not open.
7. Create or keep a user event on a holiday. Confirm both the holiday and the event are shown.
8. Confirm holiday names and weekend headers stay readable at 375px and 1440px.

## Automated tests

Run the frontend tests with Vitest. Include tests for the 11 holiday dates, observed weekend holidays, light pink holidays, light green weekend headers, and a holiday click that does not open the event form.
