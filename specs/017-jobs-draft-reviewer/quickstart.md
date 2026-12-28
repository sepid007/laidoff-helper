# Quickstart: Jobs Draft Reviewer

How to check the feature, from automated tests to a local manual pass. Use a throwaway data folder. Do not use real Jobs data.

## Prerequisites

- macOS 12.5, the project's `.venv` with Python 3.12, and Node.js 22.
- No new packages. `.env` needs `OPENAI_API_KEY` only for a real writing run.
- `export LAIDOFF_DATA_DIR=/tmp/laidoff-review-check`

## 1. Automated tests

```bash
.venv/bin/python -m pytest backend/tests -q
cd frontend && npx vitest run && npx tsc --noEmit
```

Expected: the checks below pass, and EDD, export, People, and Money tests still pass.

| Check | Spec |
| --- | --- |
| A new cover letter and a new referral request are each reviewed after the first draft, and the user can see Before, After, and the reasons for changes that were made | US1, SC-001 |
| The review call does not include the drafter's instructions, and the reviewer has no search or save step | FR-002, FR-003 |
| A missed requirement, an unsupported claim, and weak wording can each produce a specific edit | US1 |
| No reviewer edits means no revision, and the page says the reviewer found nothing to change | US1 |
| The drafter may use only one of two allowed edits, and the unused edit is not shown as a change | FR-005 |
| A reviewer edit that adds a user fact not in the resume is rejected and the fact is named; a posting company or role is not rejected for being absent from the resume | US2, SC-002 |
| Waiting research is not used as support | FR-004 |
| A user edit that adds a skill not in the resume is warned, kept, and may be approved, including after a failed claim check | US3, SC-003 |
| Five copied words from an ordinary posting sentence cause one rewrite, and a leftover stretch is shown; the same words are ignored only when they appear in the posting only as a title, name, or skill list | US4, SC-004 |
| The existing claim check runs after review and the copied-wording check; failed agent text cannot be approved as written; the user can edit it | US5, SC-005 |
| Reviewer failure shows the first draft and "This draft was not reviewed."; copied-wording and claim checks still run | US6, FR-013 |
| Nothing is approved or sent until the user approves | SC-006 |
| A draft waiting from before this feature is unchanged until the user drafts again | SC-007 |
| EDD, exports, People, and Money stay unchanged | SC-008 |

Existing draft tests must keep passing. The default fake review returns no edits, so today's letter text still reaches the existing claim check.

## 2. Manual run

1. Start the backend and frontend as usual, with `LAIDOFF_DATA_DIR` set to the throwaway folder.
2. Prepare a test application, run Research and drafts, then click Continue to drafting.
3. Confirm the cover letter shows either Before and After with reasons, or that the reviewer found nothing to change.
4. Confirm a referral request, if one was written, has its own review.
5. Edit the waiting letter and add a skill that is not on the resume. Confirm the warning names that skill and the text stays. Approve it and confirm nothing is sent.
6. If a draft fails the claim check, confirm Edit is available and Approve is not, until an edit is saved.

## 3. Compatibility

Open an application that already has a waiting cover letter from before this feature. Confirm that letter is unchanged and shows no new review. Confirm exports, the EDD record, People, and Money are unchanged.
