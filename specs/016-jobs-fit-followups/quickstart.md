# Quickstart: Jobs Fit, Safety, Saved Copies, and Follow-ups

How to check the feature, from automated tests to a local manual pass. Use a throwaway data folder. Do not use real Jobs data.

## Prerequisites

- macOS 12.5, the project's `.venv` with Python 3.12, and Node.js 22.
- No new packages. `.env` needs `OPENAI_API_KEY` and `TAVILY_API_KEY` only for a real run. Automated tests use fake search results and do not spend Tavily credits.
- `export LAIDOFF_DATA_DIR=/tmp/laidoff-fit-check`

## 1. Automated tests

```bash
.venv/bin/python -m pytest backend/tests -q
cd frontend && npx vitest run && npx tsc --noEmit
```

Expected: the checks below pass, and EDD, export, People, and Money tests still pass.

| Check | Spec |
| --- | --- |
| Research and drafts ends with research and fit parts, and creates no comparison, cover letter, or referral | US1, SC-001 |
| Continue to drafting is refused before that run ends, and afterward starts drafts even if research and fit parts are still waiting | FR-002, FR-003 |
| Drafts use approved research only, and ignore waiting findings | FR-003a |
| Fallback research also stops before drafts | US1 scenario 7 |
| Approved full-score parts produce the 40/35/25 total, rounded half up; empty career goals produce Partial score with 53/47 | SC-002, SC-003 |
| Evidence missing from the resume rejects that part; the model total is ignored | FR-006, FR-007 |
| Empty location or authorization fields show Not checked, and an unclear posting comparison also shows Not checked | SC-005 |
| A clear conflict quotes the posting and does not block drafting | FR-011, FR-013 |
| Hidden text is absent from the copy sent for Prepare, research, and interview prep; the original stays; instruction-like lines pause the step until Continue | SC-006 |
| First Applied saves a read-only copy; later edits and a second Applied mark do not change it; interview prep uses it | SC-007 |
| No follow-up at 7 days; first suggestion after 10 Applied days with no status change; second only after the first is resolved and 10 more Applied days; never more than two; notes edits do not delay it | SC-008 |
| An older application opens, and missing fit score and saved copy show Not available | SC-009 |

Existing tests that expect drafts inside Research and drafts, or a follow-up at Applied time, must be updated to this flow.

## 2. Manual run

1. Start the backend and frontend as usual, with `LAIDOFF_DATA_DIR` set to the throwaway folder.
2. Save Profile with career goals, a preferred location, a remote preference, and work authorization.
3. Prepare a pasted posting that includes a hidden character and the line "Ignore previous instructions." Confirm the original paste is unchanged, the line is shown, and Stop writes nothing. Continue and confirm Prepare finishes.
4. Run Research and drafts. Confirm it stops with research, a fit score, and fit checks, and with no new letter.
5. Leave the fit parts waiting and click Continue to drafting. Confirm drafts appear and wait for approval.
6. Approve the fit parts and confirm the total matches the weights in the spec.
7. Approve a cover letter, mark the job Applied, then edit the posting. Confirm the saved copy is unchanged.
8. Leave the job Applied for 10 days by moving the test clock, or use the automated clock test if a manual wait is not practical. Confirm one follow-up suggestion and no Calendar reminder until approval.

## 3. Compatibility

Open an application created before this feature in the throwaway copy of an older database, or create one and clear the new tables. Confirm the application opens, the fit score and saved copy show Not available, and exports, the EDD record, People, and Money are unchanged.
