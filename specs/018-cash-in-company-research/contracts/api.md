# Contract: API Changes

Routes not listed here keep their current contracts. Every Jobs route keeps the profile gate. No route applies, sends, or writes EDD, export, People, or Money data. This feature adds no route.

## Research and drafts (changed behavior)

`POST /api/jobs/applications/{id}/agent/research` keeps its current body, including optional `safety_confirmed`.

When the run starts, the server looks for reusable company research for the same company key. For each reusable topic it copies the newest approved or waiting result that finished within the last 90 days onto this application. The copy keeps the source statements, sources, dates, and approval state. The source job is not changed.

The run does not search a reused topic and does not add to `searches_used` for that topic. It still researches topics that are not reusable, including a recruiter and interview reports, then scores fit and stops. Drafting still starts only from Continue to drafting.

If no reusable topic exists, the run researches the company topics from scratch.

A request while search is not set up still fails as it does today. Reuse does not start a run by itself.

## Application research summary (changed)

`GET` of the application agent summary keeps its current shape. A reused research item or people item adds these fields in its data:

```json
{
  "reused_from_application_id": "a1",
  "reused_from_company": "First American",
  "reused_from_position": "Full Stack Senior Software Engineer (Remote)",
  "reused_finished_on": "2026-12-20"
}
```

Items that were researched for this job omit those fields. `state` on a reused item is the copied state: `approved` or `waiting`.

The run log includes one step for each reused topic, saying the topic was reused and naming the source job and finish date. That step is not a search.

## Approve and discard (unchanged route, scoped result)

Approving or discarding a reused item changes only that item on the later job. The source item on the earlier job keeps its previous state.

## Unchanged

Prepare, Continue to drafting, interview prep, resume routes, EDD routes, People, and Money keep their current contracts. Drafting uses approved research on the later job, including a reused topic that arrived approved.
