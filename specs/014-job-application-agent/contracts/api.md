# API Contract: Job Application Agent

Base URL during local development: `http://127.0.0.1:8000`

Every endpoint requires a saved profile with a name and returns `403` without one, like the other Jobs endpoints. Existing Jobs endpoints stay the same except where noted under "Changes to existing endpoints". No endpoint submits an application, sends a message, or signs in anywhere.

Shapes are described in [data-model.md](../data-model.md). Item text is returned with placeholders filled from the profile and People.

## Setup status

### `GET /api/jobs/agent/status`

```json
{ "writing": true, "search": false }
```

`writing` is true when `OPENAI_API_KEY` is set. `search` is true when `BRAVE_SEARCH_API_KEY` is set. Values are never returned.

## Prepare

### `POST /api/jobs/agent/prepare`

Body: `link` or `text`, and optional `application_id` to compare with a saved application. Makes 0 searches. Reads at most the one pasted link. Saves a Prepare run and its log, but no application.

- `200`:

```json
{
  "run": { "...": "run with steps" },
  "fields": { "company": { "value": "Northwind", "found": true }, "...": {} },
  "link_unreadable": false,
  "message": null,
  "differences": []
}
```

- When the link cannot be read, needs a sign-in, or is not a single job posting: `200` with `link_unreadable: true`, empty `fields`, and a `message` asking for the job description text.
- `400` when both or neither of `link` and `text` are given, or the link is not `http` or `https`.
- `404` when `application_id` is not saved.
- `503` when the writing service is not set up. The message says Prepare is not set up and the application form still works.

## Changes to existing endpoints

### `POST /api/jobs/applications`

Adds optional `prepare_run_id`. When given, the Prepare run is linked to the new application. All existing rules stay, including `409` for a duplicate company and position.

When the saved application starts as Applied, a follow-up suggestion is made. When it starts as Interview, an interview event suggestion is made and an Interview prep run starts if writing is set up.

### `PUT /api/jobs/applications/{id}`

Adds optional `prepare_run_id`, which links a Prepare run that was run against this application.

### `POST /api/jobs/applications/{id}/status`

Unchanged request and response. After the change is saved:

- A change to Applied makes one follow-up suggestion for that change.
- A change to Interview makes one interview event suggestion for that change and starts an Interview prep run when writing is set up.

## Agent on an application

### `GET /api/jobs/applications/{id}/agent`

Returns everything the agent panel shows.

```json
{
  "running": { "...": "run or null" },
  "runs": [ { "...": "runs newest first, each with searches_used, state, incomplete" } ],
  "items": [ { "...": "items not discarded, referral requests first in name order" } ],
  "suggestions": [ { "...": "waiting suggestions" } ],
  "waiting_count": 3
}
```

- `404` when the application is not saved.

### `POST /api/jobs/applications/{id}/agent/research`

Starts a Research and drafts run in the background. Body: optional `resume_id`, optional `resume_text`.

- `202` with the run. Earlier waiting and check-failed research items are removed.
- `404` when the application or resume version is not saved.
- `409` when a research run is already running for this application.
- `422` with `{"detail": "...", "needs": "resume"}` when there is no resume version, or `"needs": "resume_text"` when the chosen file has no readable text and no `resume_text` was given.
- `503` when writing or search is not set up. The message names which.

### `POST /api/jobs/applications/{id}/agent/interview-prep`

Starts a new Interview prep run, with 0 searches. Used for "ask for new questions".

- `202` with the run.
- `409` when an Interview prep run is already running.
- `503` when writing is not set up.

## Runs

### `GET /api/jobs/agent/runs/{run_id}`

Returns the run with its full log, oldest step first, and `searches_used` out of `15`. The page polls this every 2 seconds while `state` is `running`.

- `404` when the run is not saved.

### `POST /api/jobs/agent/runs/{run_id}/cancel`

Asks a running run to stop. The run stops before its next step, keeps its log, and keeps finished items as waiting.

- `200` with the run.
- `404` when the run is not saved.
- `409` when the run is not running.

## Items

### `PATCH /api/jobs/agent/items/{item_id}`

Body: `action` of `approve`, `discard`, or `edit`, and `text` for `edit`. An edit may include placeholders.

- `200` with the item.
- `404` when the item is not saved.
- `409` when the item is not waiting, or is `check_failed` and the action is `approve` or `edit`.
- `400` when `edit` has blank text, or the item kind has no editable text.

### `GET /api/jobs/agent/items/{item_id}/cover-letter.docx`

### `GET /api/jobs/agent/items/{item_id}/cover-letter.pdf`

Downloads an approved cover letter with the profile name and contact details filled in, as one page. File name: `Cover letter - {company} - {position}.docx` or `.pdf`.

- `404` when the item is not saved or is not a cover letter.
- `409` when the cover letter is not approved.

## Suggestions

### `PATCH /api/jobs/agent/suggestions/{suggestion_id}`

Body for a follow-up: `action` of `approve` or `dismiss`, and optional `date` for approve.

Body for an interview event: `action`, and for approve: `date`, `time`, `interviewer`, `location_or_link`.

- `200` with the suggestion and, on approve, the Calendar event.
- Follow-up approve adds a Calendar Reminder event at 09:00 local time titled `Follow up: {position} at {company}` with the default 1 hour email reminder.
- Interview approve adds a Calendar Interview event titled `Interview: {position} at {company}` with company, role, interviewer, location or link, and the default 1 hour email reminder.
- `400` with the Calendar validation message when a required field is missing or not valid. Nothing is added.
- `404` when the suggestion is not saved.
- `409` when the suggestion is not waiting.
