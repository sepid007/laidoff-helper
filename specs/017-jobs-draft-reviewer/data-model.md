# Data Model: Jobs Draft Reviewer

Existing tables stay readable. This feature adds no table and no column. It adds keys inside the existing JSON payload of a cover letter or referral request. See [research.md](./research.md) for why the review stays on the draft item.

## Draft item (existing `agent_items`)

Kinds reviewed: `cover_letter`, `referral_request`.

`comparison`, `practice_questions`, research kinds, and fit kinds are unchanged and are not reviewed.

| Field | Rules |
| --- | --- |
| `text` | The draft the user sees for approval. After a finished review this is the revised draft, or the first draft when the reviewer found nothing usable to change. If the review or the revision fails, this is the first draft. |
| `state` | `waiting` when the last claim check passes. `check_failed` when that check fails on the agent text. After the user saves an edit of a failed cover letter or referral request, the state becomes `waiting`. `approved` and `discarded` stay as they are. |
| `edited` | True after the user saves an edit. |
| `check_message` | Unchanged failure text when the last claim check fails. |
| `payload.review` | Absent or empty for a draft written before this feature. Present for a cover letter or referral request written after this feature. |

A new draft run still deletes waiting comparison, cover letter, and referral items and writes new ones. An approved draft stays approved.

## Review payload (`payload.review`)

| Field | Type | Rules |
| --- | --- | --- |
| `status` | text | `finished`, `nothing_to_change`, `not_reviewed`, or `revision_failed`. |
| `message` | text | "This draft was not reviewed." when the reviewer fails. "The revision did not finish." when the revision fails. "The reviewer found nothing to change." when there are no edits. Empty when a finished review has changes or only rejected edits. |
| `first_draft` | text | The text written before review. Kept so the user can see Before. |
| `rejected_edits` | list | Each has the proposed change, the reason if one was given, and the unsupported fact or the incomplete-review note. |
| `changes` | list | Only changes the drafter actually made. Each has the text before, the text after, and the reason. An allowed edit the drafter did not use is not listed. |
| `copied_stretches` | list | Each remaining stretch of 5 or more copied words after the one rewrite, or after the user's later edit. |
| `new_fact_warnings` | list | Facts named after the user's own edit. Empty until the user adds such a fact. |

## Reviewer edit (not stored as its own row)

Held only long enough to accept or reject it.

| Field | Rules |
| --- | --- |
| `find` | Exact text from the first draft. |
| `replace` | Proposed replacement. |
| `reason` | Required. An edit with no reason is not used. |
| `issue` | Missed requirement, unsupported claim, or weak wording. |

An edit is rejected when `replace` adds a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research. Waiting research is not a source.

## Copied stretch

Five or more words in a row, compared without regard to case, that appear in both the draft and the posting. The stretch is ignored only when every posting occurrence of those words lies inside a job title, a name, or a skill list. If those words also appear in an ordinary sentence, the stretch is kept and shown.

## New-fact warning

Created only by the user's saved edit. Names a fact about the user that is not in the resume, or another fact that is not in the posting or in approved research. The warning does not change `text` and does not by itself block approval after that edit.

## State transitions

1. Agent writes the first draft.
2. Review finishes, finds nothing to change, or fails.
3. Allowed edits may produce one revision.
4. Copied-wording check may produce one rewrite.
5. Last claim check sets `waiting` or `check_failed`.
6. The user may edit a `waiting` or `check_failed` cover letter or referral request. The saved edit sets `waiting` and may add warnings.
7. The user may approve a `waiting` draft, including one that still shows a copied stretch or a new-fact warning. The user may not approve agent text that is still `check_failed`.
8. Discard stays available. Approval is what saves the draft. Nothing is sent.

## Older drafts

A cover letter or referral request saved before this feature has no `payload.review`. It stays unchanged until the user drafts again. The page does not label it as reviewed or as not reviewed.
