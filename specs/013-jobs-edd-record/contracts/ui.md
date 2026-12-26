# UI Contract: Jobs and EDD Record

Jobs is a nav link after People and shows only its own section at `#jobs`. A user without a saved profile name sees the existing request to save a profile first. Jobs follows `docs/design/DESIGN.md`, reuses the shared Panel, Field, Button, and StatusMessage components, and uses the same tab style as People.

Tabs: Applications, Resumes, EDD record. Applications is shown first.

## Applications

- The list shows company, position, status, date applied, and resume version. A Saved application shows an empty date applied.
- Add application opens a form with company, company address, position, type of work, job ID, where I found it, link, job description, person contacted, status, date applied, resume version, and notes.
- Company and position are required. Status starts as Saved. Date applied is hidden while status is Saved. When another status is chosen, date applied starts as today and can be changed to today or an earlier date.
- The resume version list includes every saved version and a blank choice. The main version is marked.
- The job description is a large text box. The saved description can be opened in full later.
- A duplicate company and position shows a warning, and the application is not saved.
- Opening an application shows its details, its status history newest first with dates, and a Change status control. The change date starts as today and can be changed to today or earlier. A future date shows an error and saves nothing.
- Delete is offered only for Saved applications and asks for confirmation. For any other status, the page explains that applications on the EDD record cannot be deleted.

## People at this company

- Opening an application lists People whose company matches.
- When none match, it says no people from that company are saved.
- Each person has an Add follow-up button. It offers 3 days, 1 week, 2 weeks, or a picked date, counted from today. A date before today shows an error.
- When the person already has an open follow-up, the page shows that date and does not create another.

## Resumes

- Upload resume accepts the same file types as termination files, up to 10 MB.
- The list shows each version's file name, upload date, Main marker, and how many applications use it.
- Make main marks one version as main.
- Download opens the saved file.
- Delete asks for confirmation. When applications use the version, the page lists them and nothing is deleted.

## EDD record

- Weeks run Sunday through Saturday and are shown newest first, from the earliest week with activity through this week.
- Each week shows its dates, a checkbox for export, and a table with Date, Company, Address, Person contacted, Type of work, and Result.
- Each empty field shows a visible `Missing` flag that does not rely on color alone.
- A week with no rows says there is no work-search activity.
- Add activity opens a form with date, company, address, person contacted, type of work, and result. Hand-entered rows can be edited and deleted. Rows from applications open that application.
- Export PDF and Export CSV are enabled when at least one week is chosen, and download the chosen weeks.
- The page says Saved jobs are not included.
- The page has no text that suggests how to answer EDD questions.

## Certification reminder

- Shown on EDD record. It starts off.
- Turning it on asks for the first reminder date. The page then shows the next reminder dates and says they are on the Calendar.
- A myEDD link opens `https://myedd.edd.ca.gov/` in a new browser tab.
- Turning it off removes upcoming certification reminders from the Calendar.

## States

- While Jobs is loading, the page shows that it is loading.
- Each tab has an empty message when it has nothing saved.
- A failed load, save, upload, or export shows an error.
- At 375px, tables stack with labels per cell, and every control stays reachable. At 1440px, the list and details sit side by side.
