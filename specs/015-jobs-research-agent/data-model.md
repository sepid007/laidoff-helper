# Data Model: Jobs Research Agent

All changes are in the existing SQLite database, `data/laidoff.db`. Columns are added with `ALTER TABLE ... ADD COLUMN` at startup, only when missing, following the existing `profile.email` migration. One new table is added. No existing column changes meaning, and runs from feature 014 still read correctly.

## agent_runs (changed)

| Column | Type | Rule |
| --- | --- | --- |
| `research_mode` | TEXT NULL | `agent` or `standard`. Null for Prepare and Interview prep runs and for runs from feature 014 |
| `agent_failure` | TEXT NULL | Why the agent was dropped, such as "The writing service failed twice" or "3 actions in a row were refused". Set only when `research_mode = standard` because of a failure |
| `finish_reason` | TEXT NULL | The agent's reason from `finish`, when it called it |
| `actions_used` | INTEGER NOT NULL DEFAULT 0 | Tool calls the agent asked for, including refused ones. At most 60 |

Run states are unchanged: `running`, `finished`, `search_limit`, `time_limit`, `cancelled`, `failed`. Two additions apply in agent mode:

- When the 60-action limit ends the loop, the run still ends `finished`. The stop is logged, and topics with no kept finding are marked incomplete with "Stopped at the 60-action limit."
- A refused 16th search does not end the run. The run ends `finished` unless something else stops it. `search_limit` stays in use for fallback mode, as today.

## agent_run_steps (changed)

| Column | Type | Rule |
| --- | --- | --- |
| `action` | TEXT NULL | Tool name for agent steps, such as `search_web` |
| `input` | TEXT NULL | The tool input as short text: the search words, link, topic and statement, or question. People ids are kept; no contact details |
| `reason` | TEXT NULL | The agent's reason, or "No reason given" |
| `outcome` | TEXT NULL | `ran`, `refused`, or `rejected` |

`detail` keeps holding the result summary, such as "8 results", "Page read", "Kept", or "Rejected: the supporting text is not on the page", so old rows still show. New step `kind` values: `agent_action`, `finding_kept`, `finding_rejected`, `refused`, `retry`, `fallback`, `question_asked`, `context_given`. Existing kinds stay for fallback steps and drafts.

## agent_items (changed payloads only)

- The new kind `people_known` is added to `AGENT_RESEARCH_KINDS`, so reruns replace waiting ones like other research items. Its payload is `{"people": [{"person_id", "name", "company", "how_known", "statement", "supporting_text"}], "not_found": bool}`, with `sort_order` placing it before referral requests.
- `research` payload facts gain `supporting_text`. Interview report entries and recruiter leads gain `supporting_text`. Existing fields and their meaning are unchanged, so Interview prep's `_known_reports` and the UI keep working.
- Every research payload gains `"made_by": "agent" | "standard"` and, when incomplete, `"incomplete_reason"`.
- The state rules are unchanged: `waiting` to `approved` or `discarded`, per section item, with approved items never replaced (FR-017a).

## agent_questions (new)

| Column | Type | Rule |
| --- | --- | --- |
| `id` | TEXT PK | uuid hex |
| `application_id` | TEXT NOT NULL FK → `jobs_applications(id)` ON DELETE CASCADE | |
| `run_id` | TEXT NOT NULL FK → `agent_runs(id)` ON DELETE CASCADE | The run that asked |
| `question` | TEXT NOT NULL | 1–300 characters, after the blocked-terms check |
| `reason` | TEXT NULL | The agent's reason |
| `state` | TEXT NOT NULL | `waiting`, `answered`, or `skipped` |
| `answer` | TEXT NULL | 1–1,000 characters when answered |
| `asked_at` | TEXT NOT NULL | ISO time |
| `answered_at` | TEXT NULL | ISO time |
| `given_to` | TEXT NOT NULL DEFAULT '[]' | JSON list of run ids that received the answer |

Index on `(application_id, asked_at DESC)`.

State transitions: `waiting` → `answered` (with an answer) or `waiting` → `skipped`. An answered question's answer can be edited while it is answered. A skipped question is final. At the start of each Research and drafts run, every `answered` question for the application goes into the agent's starting context, and that run's id is added to `given_to`. `waiting` and `skipped` questions are not given. At most 3 questions are inserted per run.

## In-memory run objects (not stored)

- **AgentContext**: The `Runner`, `actions`, `refused_streak`, `sources` (a map from link to `{text, title, date, from_search_result, page_skipped}`), `search_cache` (a map from normalized query to results), `findings` (a list of kept findings by topic), `people_seen` (ids returned in this run), `questions_saved`, `finish_reason`, `stop`, `failure`, and the trace mask values.
- **Finding**: `{topic, statement, source, supporting_text, date, date_kind, role_match, name, title, from_search_result}`. It is stored only inside its section's item payload.

## Validation summary

- **Findings**: Must pass the 9 checks in [research.md](./research.md) R6.
- **Searches**: 1–200 characters, `kind` in `web` or `news`, no profile name, email, phone, or address. Counted at most 15, with repeats cached.
- **Page opens**: The link must be from this run's search results or be the application's link. At most 20.
- **Questions**: At most 3 per run, with no blocked terms. Answers are 1–1,000 characters.
- **Actions**: At most 60 per run.
