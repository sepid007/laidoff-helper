# Quickstart: Cash In on Company Research

How to check that a later job reuses recent company research, and that a new company is still researched from scratch. Use a throwaway data folder. Do not use real Jobs data.

## Prerequisites

- macOS 12.5, the project's `.venv` with Python 3.12, and Node.js 22.
- No new packages. `.env` needs `OPENAI_API_KEY` and `TAVILY_API_KEY` only for a real run. Automated tests use fake search results and do not spend Tavily credits. Repeated local searches reuse the 7-day cache.
- `export LAIDOFF_DATA_DIR=/tmp/laidoff-cash-in-check`

## 1. Automated tests

```bash
.venv/bin/python -m pytest backend/tests -q
cd frontend && npx vitest run && npx tsc --noEmit
```

Expected: the checks below pass, and EDD, export, People, and Money tests still pass.

| Check | Spec |
| --- | --- |
| A later job at the same company reuses What it does, Recent news, Size, Layoffs, and People you know when that research finished within 90 days, and does not search those topics again | US1, SC-001 |
| The later job still searches for a recruiter and interview reports, still scores fit, and still waits for Continue to drafting | US1, SC-003 |
| A not-found company topic within 90 days is reused and not searched again | US1 |
| Company research that finished more than 90 days ago is searched again. A finish date exactly 90 days earlier is reused | US1, SC-001, SC-007 |
| A new company, or a company name that differs by more than case or extra spaces, is researched from scratch | US2, SC-002, SC-006 |
| A reused topic keeps its source, date, approval state, and the earlier job and finish date. The earlier job stays unchanged | US3, SC-004, SC-005 |
| The newest kept result is reused even if another job discarded that topic. A topic with no kept result is searched again | US4, SC-007 |
| A cancelled, failed, time-limited, or still-running run is not reused. An incomplete topic is searched again | US4, SC-007 |
| A person added in People after reusable people research appears without a new people web search | Edge case, FR-012 |
| Discarding a reused topic and running research again on that job searches that topic and keeps the other reused topics | US4 |

## 2. Manual run

1. Start the backend and frontend with `LAIDOFF_DATA_DIR` set to the throwaway folder.
2. Save two jobs with the same company name, ignoring case and extra spaces.
3. Finish Research and drafts on the first job. Approve one company topic and leave another waiting.
4. Start Research and drafts on the second job. Confirm the reused topics show the earlier job and finish date, the approved topic arrives approved, the waiting topic arrives waiting, and the log shows those company searches were not repeated.
5. Confirm the second job still shows recruiter and interview-report research, a fit result, and Continue to drafting only after the run ends.
6. Discard a reused topic on the second job. Confirm the first job still shows that topic as it was.
7. Save a job with a different company name and confirm its company research starts from scratch.

## 3. Compatibility

Open an application researched before this feature. Confirm its existing research still opens, and that a later job can reuse it only when that research finished within the last 90 days. Confirm EDD, exports, People, and Money are unchanged.
