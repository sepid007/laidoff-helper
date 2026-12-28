# Contract: API Changes

Routes not listed here keep their current contracts. Every Jobs route keeps the profile gate. No route applies, sends, or writes EDD, export, People, or Money data. This feature adds no route.

## Continue to drafting (changed behavior, same route)

`POST /api/jobs/applications/{id}/agent/draft` keeps its current start rules and `202` response.

The draft run still writes the comparison, cover letter, and referral requests from approved research only. For each new cover letter and referral request, the run reviews the draft before saving it. The comparison is not reviewed.

## Application agent summary (changed item payload)

`GET /api/jobs/applications/{id}/agent` keeps its current shape. A cover letter or referral request written after this feature includes `payload.review`:

```json
{
  "status": "finished",
  "message": "",
  "first_draft": "Dear Hiring Manager, ...",
  "rejected_edits": [
    {
      "find": "I know Looker.",
      "replace": "I am a Looker expert.",
      "reason": "The posting asks for Looker.",
      "fact": "Looker expert"
    }
  ],
  "changes": [
    {
      "before": "I did some SQL work.",
      "after": "I built 14 SQL dashboards.",
      "reason": "The first draft was vague about the SQL work."
    }
  ],
  "copied_stretches": ["experience with distributed backend services"],
  "new_fact_warnings": []
}
```

- `status` is `finished`, `nothing_to_change`, `not_reviewed`, or `revision_failed`.
- `changes` lists only changes the drafter actually made.
- An older draft has no `payload.review`.
- `text` remains the draft used for edit, approval, copy, and download.

## Draft decision (changed)

`PATCH /api/jobs/agent/items/{id}` keeps approve, edit, and discard.

- A cover letter or referral request in `check_failed` may now be edited or discarded. It still cannot be approved while it remains `check_failed`.
- Edit body stays `{ "action": "edit", "text": "..." }`.
- A saved edit sets `edited` to true and `state` to `waiting`, including when the item was `check_failed`.
- If the edited text adds a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research, `payload.review.new_fact_warnings` names each fact. The response still returns the edited text.
- The copied-wording check runs again on the edited text. Remaining stretches are returned in `payload.review.copied_stretches`. The user's text is kept.
- A cover letter edit that is too long for one page is still refused.
- Approve of a `waiting` draft is allowed when a copied stretch or a new-fact warning is still shown.
- Practice questions keep their current edit rules and are not reviewed.

## Unchanged

Research, fit decisions, posting safety, the Applied copy, follow-ups, interview prep, downloads after approval, EDD, exports, People, and Money keep their current contracts.
