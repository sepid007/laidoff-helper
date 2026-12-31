# Contract: API Changes

Routes not listed here keep their current contracts. Every Jobs route keeps the profile gate. This feature adds no route.

## Research and drafts (changed behavior)

`POST /api/jobs/applications/{id}/agent/research` keeps its current body, including optional `safety_confirmed`.

When the run starts, the server finds research sections already approved or discarded on this same job, including Nothing found. Those closed sections are not searched and do not receive a new waiting item. Approved items stay approved. Discarded items stay discarded. Waiting items are still replaced.

The run still searches open sections: waiting, failed, or never searched. It still scores fit. Cash-in reuse from other jobs still runs, then this job's closed sections stay closed.

A later job at the same company is not closed by a discard on an earlier job.

## Retry (changed behavior)

`POST /api/jobs/applications/{id}/agent/research/{section}/retry` keeps its current path.

Retry still starts only for a failed section. If that section is already approved or discarded, the request is refused and no search starts.

## Application research summary (changed)

`GET` of the application agent summary keeps its current shape.

Approved research items stay in `items`. Discarded research sections for What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know are included so the panel can show Discarded. Other discarded drafts stay hidden, as today.

`waiting_count` still counts waiting items that a later run will replace.

## Approve and discard (unchanged route, later-run result)

Approving or discarding a research section still uses the current item action route. After that decision, a later Research and drafts run on the same job does not search that section.

## Unchanged

Prepare, Continue to drafting, interview prep, resume routes, EDD routes, People, and Money keep their current contracts. Drafting still uses approved research and still replaces waiting drafts as it does today.
