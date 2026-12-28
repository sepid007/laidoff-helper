# Data Model: Job Application Agent

All tables are added to the existing SQLite database with `CREATE TABLE IF NOT EXISTS`. No existing table changes. Times are UTC ISO strings. Dates are `YYYY-MM-DD`. IDs are UUID strings, like the Jobs tables.

## `agent_runs`

One run of the agent.

| Column | Type | Rules |
| --- | --- | --- |
| `id` | TEXT PK | |
| `application_id` | TEXT NULL | FK `jobs_applications(id)` `ON DELETE CASCADE`. Empty for a Prepare run until its fields are confirmed |
| `kind` | TEXT | `prepare`, `research`, or `interview_prep` |
| `state` | TEXT | `running`, `finished`, `search_limit`, `time_limit`, `cancelled`, `failed` |
| `input_link` | TEXT NULL | Prepare only |
| `input_text` | TEXT NULL | Prepare pasted text, or the full text read from the link |
| `resume_id` | TEXT NULL | Research only. The version used. No FK, so a later resume delete keeps the run |
| `resume_name` | TEXT NULL | Version name at run time, kept for labels |
| `resume_text` | TEXT NULL | Pasted resume text for this run, when the file could not be read |
| `result` | TEXT NULL | JSON. Prepare: the prepared fields. Others: empty |
| `incomplete` | TEXT | JSON list of section names not finished. Default `[]` |
| `searches_used` | INTEGER | Default 0. Never above 15 |
| `cancel_requested` | INTEGER | 0 or 1 |
| `error` | TEXT NULL | Short message shown to the user when `failed` |
| `started_at` | TEXT | |
| `ended_at` | TEXT NULL | Set when the state leaves `running` |

Indexes: `(application_id, started_at DESC)`.

State changes:

```text
running → finished | search_limit | time_limit | cancelled | failed
```

- `search_limit` means the 15-search budget ran out. `time_limit` means 10 minutes passed. Both keep finished results.
- `cancelled` is set when the worker sees `cancel_requested = 1`.
- At backend startup, every `running` row becomes `failed` with "The app stopped during this run."
- Only one `research` run may be `running` per application.

## `agent_run_steps`

The run log. Rows are never edited or deleted, except by cascade when the application is deleted.

| Column | Type | Rules |
| --- | --- | --- |
| `id` | INTEGER PK | Entry order |
| `run_id` | TEXT | FK `agent_runs(id)` `ON DELETE CASCADE` |
| `at` | TEXT | |
| `kind` | TEXT | `search`, `page_read`, `page_skipped`, `search_result_used`, `draft_made`, `check_failed`, `section_done`, `stopped`, `error` |
| `section` | TEXT NULL | `fields`, `comparison`, `cover_letter`, `what_it_does`, `recent_news`, `size`, `layoffs`, `interview_reports`, `recruiter`, `referral`, `practice_questions` |
| `detail` | TEXT | Search words, skip reason, draft name, or stop reason |
| `link` | TEXT NULL | Page or result link |

The run's log view adds the number of searches used out of 15.

## `agent_items`

Everything the agent produced that waits for approval.

| Column | Type | Rules |
| --- | --- | --- |
| `id` | TEXT PK | |
| `application_id` | TEXT | FK `jobs_applications(id)` `ON DELETE CASCADE` |
| `run_id` | TEXT | FK `agent_runs(id)` `ON DELETE CASCADE` |
| `kind` | TEXT | See payloads below |
| `state` | TEXT | `waiting`, `approved`, `discarded`, `check_failed` |
| `payload` | TEXT | JSON as produced by the run, with placeholders |
| `text` | TEXT NULL | Draft text, with placeholders. Editable while waiting |
| `edited` | INTEGER | 1 when the user changed `text` |
| `person_id` | TEXT NULL | Referral request only. No FK, so deleting the person keeps the draft |
| `person_name` | TEXT NULL | Name at run time, used when the person is gone |
| `resume_id` | TEXT NULL | Version used |
| `resume_name` | TEXT NULL | Version name at run time |
| `check_message` | TEXT NULL | Why the check failed |
| `sort_order` | INTEGER | Referral requests in name order, then other sections |
| `created_at` | TEXT | |
| `decided_at` | TEXT NULL | Set on approve or discard |

Rules:

- `check_failed` items cannot be approved or edited. They can be discarded.
- Only `waiting` items can be edited, approved, or discarded. `approved` and `discarded` are final.
- When a `research` run starts, `waiting` and `check_failed` items from earlier `research` runs on the same application are deleted. `waiting_count` before the run counts `waiting` items, edited or not.
- An `interview_prep` run only replaces `waiting` items of kind `practice_questions`.
- Placeholders `[Your name]`, `[Your contact details]`, and `[Their name]` are filled when an item is returned or downloaded, from the profile and the People record or `person_name`.

### Payload by kind

| Kind | Payload |
| --- | --- |
| `comparison` | `matches: [{requirement, resume_quote}]`, `gaps: [{requirement}]`, `wording: [{suggestion, resume_quote}]` |
| `cover_letter` | `{}`. The letter is in `text` |
| `referral_request` | `{}`. The message is in `text` |
| `research` | `topic` (`what_it_does`, `recent_news`, `size`, `layoffs`), `facts: [{statement, source_url, source_title, date, date_kind}]`, `not_found: bool`. One item per topic |
| `interview_reports` | `reports: [{summary, role_match, source_url, source_title, date, date_kind}]`, `not_found: bool` |
| `recruiter` | `leads: [{name, title, source_url, from_search_result}]`, `not_found: bool` |
| `practice_questions` | `questions: [{question, based_on, hint, resume_quote}]` |

- `date_kind` is `published`, `read`, or `not_shown`. Interview reports use `not_shown` instead of `read` when the report has no date.
- `role_match` is `this_role` or `other_role`.
- `based_on` is `job`, `resume`, or `interview_report`.
- `from_search_result` is true when the page was not opened.
- No payload contains an email address. Code removes any before saving.

## `agent_suggestions`

Follow-up and Interview event proposals caused by status changes.

| Column | Type | Rules |
| --- | --- | --- |
| `id` | TEXT PK | |
| `application_id` | TEXT | FK `jobs_applications(id)` `ON DELETE CASCADE` |
| `status_change_id` | TEXT | FK `jobs_status_changes(id)` `ON DELETE CASCADE` |
| `kind` | TEXT | `follow_up` or `interview_event` |
| `proposed_on` | TEXT NULL | Follow-up date. Empty for an interview until the user enters one |
| `note` | TEXT NULL | For example "7 days after the date applied is already past, so today is suggested." |
| `state` | TEXT | `waiting`, `approved`, `dismissed` |
| `event_id` | TEXT NULL | FK `calendar_events(id)` `ON DELETE SET NULL`. Set on approve |
| `created_at` | TEXT | |
| `decided_at` | TEXT NULL | |

Rules:

- `UNIQUE (status_change_id, kind)`. A suggestion is never made twice for one status change, so a dismissed suggestion does not come back.
- A follow-up's `proposed_on` is the change date plus 7 days, or today when that is past.
- Approving a follow-up may change the date. Approving an interview event needs date, time, interviewer, and location or link.

## Prepared fields

Stored in `agent_runs.result` for a Prepare run and returned to the page. Not saved as an application until the user confirms.

```text
fields: {
  company, company_address, position, type_of_work, job_id, found_at, link, description
} → each { value: string | null, found: bool }
link_unreadable: bool
message: string | null
differences: [{ field, saved, prepared }]   // only when Prepare runs on a saved application
```

- `description` is always the full posting text.
- `link` is the pasted link when one was given.
- `found = false` means the page shows the field as not found and leaves it empty.

## Relationships

```text
jobs_applications 1 ─ * agent_runs 1 ─ * agent_run_steps
jobs_applications 1 ─ * agent_items * ─ 1 agent_runs
jobs_applications 1 ─ * agent_suggestions * ─ 1 jobs_status_changes
agent_suggestions 0..1 ─ 1 calendar_events
```

Deleting a Saved application deletes its runs, steps, items, and suggestions. Applications with any other status cannot be deleted, so those records stay.
