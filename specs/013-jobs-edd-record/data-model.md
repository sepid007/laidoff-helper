# Data Model: Jobs and EDD Record

Dates are `YYYY-MM-DD` local calendar dates. Today is the local date on the computer running the app. Jobs records belong to the one local user and require a saved profile with a name.

## Job Application

| Field | Meaning |
| --- | --- |
| id | Unique application id. |
| company | Required. Saved without surrounding spaces. |
| company_address | Optional. |
| position | Required. Saved without surrounding spaces. |
| type_of_work | Optional. |
| job_id | Optional job ID from the posting. |
| found_at | Optional. Where the user found the job. |
| link | Optional posting link. |
| description | Optional full job description text. Kept after the posting is gone. |
| person_contacted | Optional. |
| notes | Optional. |
| status | Saved, Applied, Interview, Offer, Rejected, or No response. This is the application's result. |
| applied_on | Date applied. Empty while the application has never left Saved. Today or earlier. |
| resume_id | Optional resume version used. |
| created_at | When the application was saved. |
| updated_at | When the application was last changed. |

## Status Change

| Field | Meaning |
| --- | --- |
| id | Unique status change id. |
| application_id | The application this change belongs to. |
| status | The status set by this change. |
| changed_on | Change date. Starts as today. Today or earlier. |
| is_start | True for the change that first set a status other than Saved. Its date follows `applied_on`. |
| created_at | When the change was saved. Orders changes that share a date. |

## Resume Version

| Field | Meaning |
| --- | --- |
| id | Unique resume id. |
| original_name | Uploaded file name. |
| stored_name | File name in the local uploads folder. |
| content_type | Uploaded file type. |
| size_bytes | File size. 10 MB or less. |
| is_main | True for at most one version. |
| uploaded_at | When the version was uploaded. |

## Work-Search Activity

A hand-entered EDD record row.

| Field | Meaning |
| --- | --- |
| id | Unique activity id. |
| activity_on | Required date. |
| company | Optional. |
| company_address | Optional. |
| person_contacted | Optional. |
| type_of_work | Optional. |
| result | Optional free text. |
| created_at | When the activity was saved. |
| updated_at | When the activity was last changed. |

## Certification Reminder

| Field | Meaning |
| --- | --- |
| enabled | Off by default. |
| first_on | First reminder date. Today or later when turned on. |
| updated_at | When the setting last changed. |

## Certification Event Link

| Field | Meaning |
| --- | --- |
| event_id | A Calendar event created by the certification reminder. |
| occurs_on | The reminder date for that event. |

Each linked Calendar event is a Reminder titled `Certify for unemployment benefits`, at 9:00 local time, with one email reminder 1 hour before. Its notes contain `https://myedd.edd.ca.gov/`.

## People follow-up change

`people_follow_ups.contact_id` becomes optional. A follow-up added from Jobs has no contact entry. All other follow-up rules stay as in `specs/012-people-network/data-model.md`.

## EDD Record Row

Built when requested. Not stored.

| Value | Meaning |
| --- | --- |
| week_start | The Sunday that starts the row's week. |
| date | Row date. |
| company | Company. |
| company_address | Company address. |
| person_contacted | Person contacted. |
| type_of_work | Type of work. |
| result | Application status for this row, or the hand-entered result. |
| missing | Empty fields among company, company address, person contacted, type of work, and result. |
| source | `application` or `activity`, with that record's id. |

## Relationships

- One application has many status changes.
- One application may record one resume version. One resume version may be used by many applications.
- One application has zero or more EDD rows. One activity has one EDD row.
- One certification reminder setting has up to 26 linked Calendar events.
- Applications match People by company. No link is stored.

## Validation

- Company and position are required.
- No two applications share company and position, ignoring letter case and surrounding spaces.
- Status must be one of the six statuses.
- `applied_on` is empty while the application has never left Saved, and set as soon as it has. It cannot be after today.
- A status change date cannot be after today. A change to the current status is rejected.
- Only an application whose current status is Saved can be deleted.
- A resume version used by any application cannot be deleted.
- A resume file must use an allowed file type and be 10 MB or less.
- An activity date is required.
- The certification first date must be today or later when the reminder is turned on.

## State

- **Saved**: Not on the EDD record and can be deleted. Has no date applied if it never left Saved.
- **Applied, Interview, Offer, Rejected, No response**: On the EDD record and cannot be deleted.
- Saving the application creates the first status change. The first change from Saved sets `applied_on` to that change date and marks that change as the start. Later changes add history rows. Changing back to Saved removes the application from the EDD record and allows delete. The date applied stays saved.

## EDD rows for one application

1. If the current status is Saved, there are no rows.
2. The date-applied row is in the week of `applied_on`. Its result is the last non-Saved status change dated on or before that Saturday. If there is none by then, it uses the first non-Saved status change dated after that week.
3. Each later week that has a non-Saved status change has one row, dated with that week's last non-Saved change, with that status as the result.
4. Changes in the date-applied week and changes to Saved add no row.
