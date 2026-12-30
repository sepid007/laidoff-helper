# Data Model: User Accounts and Login

**Date**: 2026-12-29 | **Plan**: [plan.md](./plan.md)

## Files on disk

```text
<data folder>/
├── accounts.db              # users, sessions, limits. Never holds private records
├── accounts.key             # random signing key for emailed links, readable only by the owner
├── users/
│   ├── <user id>/
│   │   ├── laidoff.db       # the existing 37 tables, unchanged
│   │   └── uploads/
│   └── <user id>.partial/   # only while data is being moved or a demo is being built
├── backups/
│   └── before-accounts-<date and time>/
├── laidoff.db               # data from before accounts. Never changed by this feature
└── uploads/                 # files from before accounts. Never changed by this feature
```

New folders are readable only by the computer user who runs the app. A user ID is always a UUID and is checked before it is used in a path.

## accounts.db

### user

The first five fields come from the library.

| Field | Type | Rule |
| --- | --- | --- |
| `id` | UUID | Primary key. Names the user's folder |
| `email` | text | Unique, ignoring letter case. Spaces at the ends are removed |
| `hashed_password` | text | Argon2id, written only by the library |
| `is_active` | boolean | True |
| `is_verified` | boolean | True after an emailed link is used |
| `is_superuser` | boolean | Library field. Always false and never used |
| `must_confirm` | boolean | True if email was set up at signup. Cleared by confirming, by an emailed reset, or by the reset command |
| `is_demo` | boolean | At most one account |
| `reset_link_hash` | text, optional | SHA-256 of the newest reset link |
| `confirm_link_hash` | text, optional | SHA-256 of the newest confirmation link |
| `created_at` | time | UTC |

**An account can log in when** the password is correct, `is_active` is true, and `must_confirm` is false.

### accesstoken (session)

| Field | Type | Rule |
| --- | --- | --- |
| `token` | text | Primary key. Created by the library |
| `user_id` | UUID | Links to `user`. Deleted with it |
| `created_at` | time | Rejected after 30 days |
| `last_used_at` | time | Rejected after 7 days without use. Updated at most once an hour |

### login_failure

| Field | Type | Rule |
| --- | --- | --- |
| `id` | integer | Primary key |
| `email_key` | text | SHA-256 of the cleaned address, so attempted addresses are not stored as text |
| `source` | text | The requesting address |
| `at` | time | Deleted after 24 hours |

Refuse when an `email_key` has 5 rows, or a `source` has 20, within 15 minutes. The wait is 15 minutes from the newest counted failure. Refused attempts are not counted. A completed reset deletes that address's rows.

### email_request

| Field | Type | Rule |
| --- | --- | --- |
| `id` | integer | Primary key |
| `email_key` | text | As above |
| `at` | time | Deleted after 24 hours |

At most 3 per address per hour, counting confirmation, reset, and "you already have an account" emails together.

### existing_data

| Field | Type | Rule |
| --- | --- | --- |
| `id` | integer | Always 1, so the data can be assigned only once |
| `user_id` | UUID | The account that received it |
| `assigned_at` | time | UTC |
| `backup_path` | text | Where the backup is |

## Each user's laidoff.db

No table, column, or key changes. Ownership comes from which file is open. FR-010 maps as follows:

| Record | Tables |
| --- | --- |
| Profile and paperwork | `profile`, `termination_files` |
| Checklist | `checklist`, `checklist_tasks`, `checklist_task_notes` |
| Journals | `journal_lock`, `journals` |
| Calendar and reminders | `calendar_events`, `email_reminders` |
| People | `people`, `people_contacts`, `people_follow_ups` |
| Money | `money_settings`, `money_severance`, `money_unemployment`, `money_income`, `money_bills`, `money_spendings`, `money_documents`, `money_hardship_drafts` |
| Jobs and resumes | `jobs_applications`, `jobs_status_changes`, `jobs_activities`, `jobs_resumes`, `jobs_certification`, `jobs_certification_events`, `jobs_fit_scores`, `jobs_fit_checks`, `jobs_applied_copies`, `jobs_followup_suggestions` |
| Agent | `agent_runs`, `agent_run_steps`, `agent_items`, `agent_questions`, `agent_suggestions` |
| Settings and saved searches | `app_settings`, `search_cache` |

## Kept only in memory

| Item | Contents | Rule |
| --- | --- | --- |
| Current user | User ID and session | Set per request or job. Missing means no data can be opened |
| Journal unlock | Journal token, user ID, login session, journal key | Works only with the same user and the same login session |
| Trace masks | Names and contact details to hide | One set per run |

## State changes

**Account**

```text
signup, email off ──────────────► usable, not verified
signup, email on ──► waiting ───► usable, verified        (link and password)
                       │
                       └────────► usable, not verified    (reset command)
```

**Session**: `active → ended` on logout, on any password change, after 7 days unused, or after 30 days. An ended session never becomes active again.

**Existing data**: `unassigned → assigned`, once.
