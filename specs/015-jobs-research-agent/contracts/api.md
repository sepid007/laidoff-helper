# Contract: API Changes

Only the routes below change or are added. All other routes from feature 014, including Prepare, item approval, cover letter downloads, and suggestions, keep their contracts. All routes keep the profile gate.

## GET /api/jobs/agent/status (changed)

```json
{ "writing": true, "search": true, "tracing": false }
```

`tracing` is true only when both Langfuse keys are set. No key values are returned.

## POST /api/jobs/applications/{id}/agent/research (unchanged request)

The response is the run (202), with the new run fields below. A new run immediately gets `context_given` steps that list the approved sections and the answered questions given to the agent.

## Run object (changed)

New fields, added to every run response from `GET /api/jobs/agent/runs/{id}`, the summary, and research starts:

```json
{
  "research_mode": "agent",
  "agent_failure": null,
  "finish_reason": "I found facts for every topic except layoffs.",
  "actions_used": 23,
  "max_actions": 60,
  "max_searches": 15
}
```

## Step object (changed)

```json
{
  "at": "2026-12-27T19:20:04+00:00",
  "kind": "agent_action",
  "section": null,
  "detail": "8 results",
  "link": null,
  "action": "search_web",
  "input": "Northwind layoffs 2026 (news)",
  "reason": "Check for recent layoffs before the interview.",
  "outcome": "ran"
}
```

`action`, `input`, `reason`, and `outcome` are null on steps from feature 014 runs and on non-agent steps.

## GET /api/jobs/applications/{id}/agent (changed)

Adds `questions`: every `waiting` and `answered` question for the application, newest first. `skipped` questions are left out.

```json
{
  "questions": [
    {
      "id": "q1",
      "run_id": "r9",
      "question": "Is this the Northwind in Oakland, CA, or Northwind Traders in Seattle?",
      "state": "waiting",
      "answer": null,
      "asked_at": "2026-12-27T19:21:00+00:00",
      "answered_at": null
    }
  ]
}
```

## PATCH /api/jobs/agent/questions/{id} (new)

Request:

```json
{ "action": "answer", "answer": "The one in Oakland." }
```

or

```json
{ "action": "skip" }
```

Rules:

- `answer` needs 1–1,000 characters after trimming, or the route returns 400 "Write an answer, or skip the question."
- Answering an `answered` question replaces the answer.
- `skip` is allowed only from `waiting`. Otherwise the route returns 409 "This question is already answered."
- Any action on a `skipped` question returns 409 "This question was skipped."
- An unknown id returns 404 "Question not found".
- The response is the updated question.

Answering never starts a run. The answer goes to the agent at the next Research and drafts run.
