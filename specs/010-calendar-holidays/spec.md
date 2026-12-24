# Feature Specification: Calendar Holidays

**Feature Branch**: `010-calendar-holidays`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "on the calendar specify the federal holidays and display them with light pink. Also change the header color of the Saturday and Sunday to light green"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See federal holidays on the calendar (Priority: P1)

The user opens Calendar and sees United States federal holidays. Each holiday is labeled with its name and shown in light pink, so the user can tell a holiday from a normal day and from their own events.

**Why this priority**: The user asked to specify the federal holidays and display them in light pink.

**Independent Test**: Open Calendar, move to a month that contains a federal holiday, and confirm the holiday name is shown in light pink. Confirm a day with no holiday is not shown in light pink.

**Acceptance Scenarios**:

1. **Given** Calendar is open, **When** the user views a month that contains a federal holiday, **Then** that holiday is shown with its name and in light pink.
2. **Given** a federal holiday, **When** the user looks at month, week, or list view, **Then** the holiday is shown in that view.
3. **Given** a day that is not a federal holiday, **When** the user views Calendar, **Then** that day is not shown as a holiday.
4. **Given** a federal holiday, **When** the user views it, **Then** the user cannot edit or delete it as one of their own events.
5. **Given** a federal holiday and a user event on the same day, **When** the user views that day, **Then** both the holiday and the event are shown.

---

### User Story 2 - See weekend headers in light green (Priority: P1)

The user opens Calendar and sees the Saturday and Sunday headers in light green. Weekday headers stay as they are.

**Why this priority**: The user asked to change the Saturday and Sunday header color to light green.

**Independent Test**: Open Calendar in month view and in week view. Confirm the Saturday and Sunday headers are light green, and the Monday through Friday headers are not.

**Acceptance Scenarios**:

1. **Given** month view, **When** the user looks at the day headers, **Then** Saturday and Sunday are light green.
2. **Given** week view, **When** the user looks at the day headers, **Then** Saturday and Sunday are light green.
3. **Given** month or week view, **When** the user looks at Monday through Friday headers, **Then** those headers are not light green.

---

### Edge Cases

- What happens when a federal holiday falls on a Saturday or Sunday? The holiday is shown on its official date in light pink. If the observed weekday is different, that observed day is also shown in light pink and labeled as observed.
- What happens when the user moves to another month or year? The federal holidays for the dates in view are shown.
- What happens when a holiday and a user event fall on the same day? Both remain visible. The holiday stays light pink, and the event keeps its own appearance.
- What happens when Calendar is opened with no user events? Federal holidays are still shown.
- Holidays do not send email reminders.
- The user cannot create, edit, or delete a federal holiday.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Calendar MUST show United States federal holidays.
- **FR-002**: The federal holidays MUST be New Year's Day, Birthday of Martin Luther King, Jr., Washington's Birthday, Memorial Day, Juneteenth National Independence Day, Independence Day, Labor Day, Columbus Day, Veterans Day, Thanksgiving Day, and Christmas Day.
- **FR-003**: Each holiday MUST be shown with its name.
- **FR-004**: Each holiday MUST be displayed in light pink.
- **FR-005**: Holidays MUST appear in month, week, and list views.
- **FR-006**: When a federal holiday falls on a weekend and is observed on a different weekday, Calendar MUST also show that observed day in light pink and label it as observed.
- **FR-007**: A holiday MUST NOT be editable or deletable as a user event.
- **FR-008**: A holiday MUST NOT send an email reminder.
- **FR-009**: The Saturday and Sunday headers in month view and week view MUST be light green.
- **FR-010**: Monday through Friday headers MUST keep their current color.
- **FR-011**: Holiday names, weekend headers, and nearby text MUST remain readable.
- **FR-012**: Calendar MUST continue to follow `docs/design/DESIGN.md` and remain usable at 375px and 1440px.
- **FR-013**: Existing calendar events, reminders, and the rule that Calendar shows only its own section MUST stay the same.

### Key Entities

- **Federal Holiday**: One United States federal holiday on a calendar date. It has a name, a date, and whether that date is the official holiday or the observed weekday.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of the 11 federal holidays are shown with their names in the year the user is viewing.
- **SC-002**: 100% of shown holidays use light pink.
- **SC-003**: 100% of Saturday and Sunday headers in month and week views use light green.
- **SC-004**: 0% of Monday through Friday headers use the weekend light green.
- **SC-005**: A user can open Calendar and identify a holiday in the current month in under 30 seconds.
- **SC-006**: Holiday names and weekend header text remain readable at 375px and 1440px.

## Assumptions

- Federal holidays means United States federal holidays.
- The 11 holidays named in the requirements are the full set for this feature.
- Inauguration Day is not included, because it is not a nationwide federal holiday every year.
- Holidays are shown for whichever month, week, or list the user is viewing, including other years.
- Holidays are display-only. They are not saved as user events.
- Light pink and light green are light enough to stand out, and dark enough text is used so the names and headers stay readable.
- List view has no Saturday or Sunday column headers, so the light green header change applies to month view and week view.
- Existing Calendar behavior from the calendar reminders feature stays in place.
