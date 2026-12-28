# Data Model: Cash In on Company Research

Existing tables stay readable. This feature adds fields inside existing research items. Nothing existing is renamed or deleted. See [research.md](./research.md).

## Company key (existing application field, new comparison)

Applications keep their saved company name. Reuse compares a derived company key.

| Rule | Meaning |
| --- | --- |
| Trim | Leading and trailing spaces are ignored. |
| Extra spaces | Repeated spaces inside the name are collapsed. |
| Letter case | Case is ignored. |
| Other differences | A different spelling, including a parent company and a division, is a different company. |

## Reusable company topic (existing `agent_items`)

Reusable kinds and topics:

| Item | Topic |
| --- | --- |
| `research` | `what_it_does`, `recent_news`, `size`, `layoffs` |
| `people_known` | People you know |

Not reusable: `interview_reports`, `recruiter`, fit parts, drafts, and practice questions.

A topic can be copied only when its research run is `finished`, the topic has no incomplete reason, the item is `approved` or `waiting`, and the run finished no more than 90 days before the later run starts. A not-found topic with no incomplete reason counts as finished.

When several jobs have a kept result for the same topic, the newest result within those 90 days is the one copied. A discarded result is ignored.

## Reused finding (copied `agent_items` row)

The later job receives a new item. The source item stays as it was.

| Field | Rules |
| --- | --- |
| `id` | New id for the later job. |
| `application_id` | The later job. |
| `run_id` | The later job's current research run. |
| `kind`, topic, facts or people | Copied from the source item. Sources, statements, and dates stay the same. |
| `state` | Copied. `approved` stays `approved`. `waiting` stays `waiting`. |
| `reused_from_application_id` | The job the result was copied from. |
| `reused_from_company` | That job's company, for display. |
| `reused_from_position` | That job's position, for display. |
| `reused_finished_on` | Local date the source research finished. Later reuse uses this date for the 90-day check. |

These four reuse fields live in the item data. Older items without them are ordinary research, not reused copies.

## People refresh

When People you know is reused, the copied people list is checked against People saved now for the same company key.

| Case | Result |
| --- | --- |
| Person still saved | Keep the copied entry. |
| Person no longer saved for that company | Leave that person out of the later job's copy. The earlier job's item stays unchanged. |
| Person saved for that company after the earlier research | Add name, company, and how known. Do not add email, phone, or notes. |

No web search is used for this refresh.

## Run and search accounting

| Record | Rule |
| --- | --- |
| Later research run | Still one research run for the later job. |
| Reused topic | No search is spent, and the log records the reuse. |
| Recruiter, interview reports, and any company topic that is not reusable | Searched under the existing limits. |
| Earlier job | Its runs, items, and approval states are not updated by the copy. |

## State transitions

```text
earlier topic approved or waiting, finished within 90 days
  -> later job copy with the same state

later job approves a waiting copy
  -> later copy approved; earlier item unchanged

later job discards a copy
  -> later copy discarded; earlier item unchanged
  -> a later rerun on that job may research the topic again

kept result becomes older than 90 days
  -> later research searches that topic again
  -> earlier item stays on the earlier job
```

## Deletion

Deleting a job deletes that job's items, as today. A later job that already received a copy keeps its copy. If no remaining job holds a reusable result for a topic, the next research run searches that topic again.
