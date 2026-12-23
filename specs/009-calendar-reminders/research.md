# Research: Calendar Email Reminders

## Event storage

- **Decision**: Store calendar events and reminders in the existing SQLite database. Store each event time in UTC, and also store the user's time zone.
- **Rationale**: The user asked to use the existing database, with times in UTC plus the user's time zone.
- **Alternatives considered**: A separate calendar database, and storing only local times without UTC.

## Reminder job

- **Decision**: Run a scheduled job every minute inside the existing local backend. The backend keeps running after the page is closed, so due reminders can still be sent.
- **Rationale**: The user asked for a job every minute, and chose to keep the local app service running after the page is closed.
- **Alternatives considered**: Sending reminders only while the page is open, and hosting the job on a separate cloud service.

## Job hosting and cost

- **Decision**: Host the minute job on the same local computer as the app. Hosting cost is $0. Do not add a cloud host.
- **Rationale**: The project must run locally on macOS 12.5 without Docker. A local job fits that stack and needs no hosting account.
- **Alternatives considered**: A cloud scheduler or a hosted server. Those add hosting cost and move the app off the local computer.

## Email service

- **Decision**: Use Resend. Keep the API key in `.env`.
- **Rationale**: This app sends reminders to one person, so volume stays low. Resend's free plan includes 3,000 emails a month and 100 a day, which covers test emails and reminders for one user at $0. Amazon SES is cheaper per email, about $0.10 to $0.16 per 1,000 emails, but it has no free monthly allowance, starts in a sandbox that can send only to verified addresses, and needs an AWS account. Resend is the better fit for this local, low-volume app.
- **Alternatives considered**: Amazon SES, which is cheaper at high volume but heavier to set up for one local user.

### Cost comparison

| Service | Free allowance | Paid rate | Fit for this app |
| --- | --- | --- | --- |
| Resend | 3,000 emails a month, 100 a day | Pro is $20 a month for 50,000 emails | Recommended. Expected use stays on the free plan. |
| Amazon SES | No free monthly email allowance | About $0.10 per 1,000 emails on demand, or $0.16 per 1,000 on the default new-account plan | Cheaper only if volume grows far beyond one user. |

Prices were checked against the public Resend and Amazon SES pricing pages in December 2026.

## Calendar component

- **Decision**: Use FullCalendar for the month, week, and list views.
- **Rationale**: The user asked to use an existing calendar component. FullCalendar already provides month, week, and list views in React.
- **Alternatives considered**: Building the three views by hand, and react-big-calendar, which does not provide the same list view out of the box.

## Profile email

- **Decision**: Add an email address to Profile. For now, a saved address is treated as verified without a confirmation email.
- **Rationale**: The user asked to modify Profile and ask for an email address, and chose that verification approach for now.
- **Alternatives considered**: A confirmation email or a verification code.

## Build order

- **Decision**: Build in this order: calendar, test email, reminders, then the minute job.
- **Rationale**: The user asked for that order.
- **Alternatives considered**: Building the job first.

## Reminder rules

- **Decision**: Keep the reminder choices at the event time, 15 minutes before, 1 hour before, and 1 day before. Default to 1 hour before. Never send the same reminder twice. Retry a failed send. Show failed reminders in the app. Send a missed reminder late only if the event has not started. Editing reschedules reminders. Deleting, after confirmation, cancels them.
- **Rationale**: These rules come from the feature spec and the clarification that kept the original reminder choices.
- **Alternatives considered**: Sending one reminder two days before the event day.
