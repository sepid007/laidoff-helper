# Data Model: Skip Closed Research Sections

Existing tables stay readable. This feature adds no table and no column. It changes which existing research items a later run treats as closed. See [research.md](./research.md).

## Research section

One searchable part of a job's research.

| Section | Stored kind | Topic |
| --- | --- | --- |
| What it does | `research` | `what_it_does` |
| Recent news | `research` | `recent_news` |
| Size | `research` | `size` |
| Layoffs | `research` | `layoffs` |
| Interview reports | `interview_reports` | Interview reports |
| Recruiter | `recruiter` | Recruiter |
| People you know | `people_known` | People you know |

Each item keeps its current payload: findings or people, or Nothing found, plus source and date when a result is shown. Search failure and Searching stay payload states. The user's decision stays the item state: `waiting`, `approved`, or `discarded`.

Not covered: fit parts, cover letters, resume comparison, referral requests, and practice questions.

## Closed research section

A section is closed on a job when that job has an `approved` or `discarded` item for it.

| Rule | Meaning |
| --- | --- |
| Approved findings | Closed. The approved item stays. |
| Approved Nothing found | Closed. The approved empty result stays. |
| Discarded findings | Closed. The discarded item stays discarded. |
| Discarded Nothing found | Closed. The empty result does not return as waiting. |
| Waiting | Open. A later Research and drafts run searches it again and replaces the waiting item. |
| Failed | Open. A later run or Retry searches it again. |
| Never searched | Open. The first research run searches it. |
| Other job | A close on one job does not close the same topic on a different job. |

If a job somehow has both a discarded item and a later waiting item for the same section, the waiting item means the section is open again only if the later run was allowed to search it. After this feature, a later run must not create that waiting item while the discarded item is the closed decision.

## Later research run

At the start of Research and drafts on a job:

1. Remove waiting research items, as today.
2. Keep approved research items.
3. Keep discarded research items.
4. Mark each closed section so the run does not search it and does not save a new item for it.
5. Search every open research section.
6. Score fit, as today.

A skipped closed search does not add to searches used.

## Retry

Retry is allowed only when the section is failed and not closed. A closed section cannot be retried.

## Relationships

- One job has many research items.
- One research section on a job has at most one current approved or waiting item after a finished run. Discarded items remain stored for the closed check.
- Cash-in reuse still copies approved or waiting company topics from other jobs. A topic closed on this job is not searched on this job, even if cash-in previously would have searched a discarded reused topic again.
