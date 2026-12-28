# Data Model: Jobs Fit, Safety, Saved Copies, and Follow-ups

Existing tables stay readable. This feature only adds columns, tables, and item kinds. Nothing existing is renamed or deleted. See [research.md](./research.md) for why new follow-ups use a new table.

## Profile (existing, columns added)

| Field | Type | Rules |
| --- | --- | --- |
| `career_goals` | text, optional | Empty means career goals are not scored and the result is a Partial score. Never filled by a guess. |
| `preferred_locations` | text, optional | Empty means the location check is Not checked. |
| `remote_preference` | text, optional | Empty means the remote check is Not checked. |
| `work_authorization` | text, optional | Empty means the work-authorization check is Not checked. |

Existing Profile fields stay as they are.

## Fit score (`jobs_fit_scores`, new)

One current row per application. A new research-and-fit run replaces the application's previous fit row and its waiting fit parts. Approved fit parts from an earlier run stay in history only if the implementation keeps old item rows; the current score shown on the application is the latest run's score.

| Field | Type | Rules |
| --- | --- | --- |
| `id` | text | |
| `application_id` | text | One current score per application. |
| `run_id` | text | The research-and-fit run that produced it. |
| `partial` | boolean | True when career goals were empty at scoring time. |
| `career_goals_used` | text | The career goals text used, or empty. |
| `profile_note` | text | Set when Profile career goals later differ from `career_goals_used`. |
| `created_at` | text | |

The total is not stored as a model result. It is calculated when the used parts are all approved.

Older applications with no row show Not available.

## Fit part (existing `agent_items`, new kinds)

Kinds: `fit_skills`, `fit_experience`, `fit_goals`.

| Field | Rules |
| --- | --- |
| `state` | `waiting`, `approved`, `discarded`, or `check_failed`. |
| `payload.score` | Whole number from 0 to 100, absent when the part could not be scored. |
| `payload.reason` | Why that score was given. |
| `payload.evidence` | Resume quote. Rejected when the quote is not in the resume used for the run. |
| `payload.unscored_reason` | Present when the part could not be scored. |

`fit_goals` is not created when career goals are empty.

Total rules:

- Full score, all three parts approved: round half up of skills × 0.40 + experience × 0.35 + career goals × 0.25.
- Partial score, skills and experience approved: round half up of skills × 0.53 + experience × 0.47.
- Any used part still waiting: total not final.
- Any used part discarded or unscored: total Not available.

## Fit check (`jobs_fit_checks`, new)

One current row per application, replaced by the next research-and-fit run.

| Field | Rules |
| --- | --- |
| `location_result` | `conflict`, `no_conflict`, or `not_checked`. |
| `location_quote` | Posting text used, empty when Not checked. |
| `remote_result` | `conflict`, `no_conflict`, or `not_checked`. |
| `remote_quote` | Posting text used, empty when Not checked. |
| `authorization_result` | `conflict`, `no_conflict`, or `not_checked`. |
| `authorization_quote` | Posting text used, empty when Not checked. |

Not checked when the related Profile field is empty, the posting states no matching fact, or the comparison is unclear.

## Posting safety result (not stored as the original posting)

Computed when Prepare, research, or interview prep is about to send posting text.

| Field | Rules |
| --- | --- |
| `instruction_lines` | Visible lines that match the instruction-like phrase list. |
| `cleaned_text` | Copy sent to the writing service. Not written back over the original. |
| `confirmed` | The step sends the cleaned text only after the user continues. |

The application `description` and the pasted Prepare text stay unchanged.

## Applied copy (`jobs_applied_copies`, new)

| Field | Rules |
| --- | --- |
| `application_id` | Unique. The first Applied mark creates the only row. |
| `applied_on` | Date of that first Applied mark. |
| `posting_text` | Posting text at that moment. |
| `resume_text` | Resume text at that moment. Empty means Not available. |
| `letter_text` | Approved cover letter at that moment. Empty means Not available. |
| `created_at` | |

No update. A later Applied mark does not replace the row. Applications already Applied before this feature have no row and show Not available.

## Follow-up suggestion

Existing `agent_suggestions` follow-ups stay. New ones are rows in `jobs_followup_suggestions`.

| Field | Rules |
| --- | --- |
| `id` | |
| `application_id` | |
| `sequence` | 1 or 2. At most two suggestions per application, counting old and new rows, including dismissed ones. |
| `proposed_on` | The day the suggestion is created. |
| `state` | `waiting`, `approved`, or `dismissed`. |
| `event_id` | Calendar reminder after approval. |
| `created_at` | |
| `decided_at` | Set on approval or dismissal. The second suggestion counts 10 days from this date. |

Creation rules:

- Current status must be Applied.
- No follow-up for that application may already be waiting.
- First new suggestion: 10 days since the latest status change, and no status change in between.
- Second suggestion: the first suggestion is approved or dismissed, and 10 days have passed since `decided_at`, with status still Applied and unchanged.
- A status change, a non-Applied status, a waiting suggestion, or two already created suggestions prevents a new row.
- Edits to notes, person contacted, or next step do not change the count.
- Marking Applied again does not by itself create a row.

## State transitions

- Research-and-fit run: running → finished. Continue to drafting stays unavailable until finished.
- Fit part: waiting → approved or discarded. The total becomes final only after every used part is approved.
- Posting safety: lines shown → user continues or stops. Stop writes nothing.
- Applied copy: absent → saved on first Applied. Never replaced.
- Follow-up: absent → waiting → approved or dismissed. Approved follow-ups and their Calendar reminders stay.
