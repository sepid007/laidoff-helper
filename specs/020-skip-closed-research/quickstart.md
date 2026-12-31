# Quickstart: Skip Closed Research Sections

How to check that a later research run skips sections the user already approved or discarded, and still searches sections that are waiting, failed, or never searched. Use a throwaway data folder. Do not use the real Jobs data folder.

## Prerequisites

- macOS 12.5, the project's `.venv` with Python 3.12, and Node.js 22.
- No new packages. `.env` needs the writing and search keys only for a real run. Automated tests use fake search results.
- `export LAIDOFF_DATA_DIR=/tmp/dorood-skip-closed-research`

## 1. Automated tests

```bash
.venv/bin/python -m pytest backend/tests -q
cd frontend && npx vitest run && npx tsc --noEmit
```

Expected: the checks below pass, and earlier Jobs, cash-in, EDD, People, and Money tests still pass.

| Check | Spec |
| --- | --- |
| Discarded Nothing found Layoffs is not searched on a later run and does not return as waiting | US1, SC-002, SC-004 |
| Approved Nothing found Layoffs is not searched on a later run and stays approved | US1, SC-001, SC-004 |
| Approved findings stay unchanged and are not searched again | US1, US3, SC-001 |
| Discarded findings do not reappear and are not searched again | US1, SC-002 |
| A waiting section is searched again and replaced | US2, SC-003 |
| A failed section is searched on a later full run, and Retry searches only that failed section | US2, SC-003 |
| Retry on a closed section is refused | FR-008 |
| One closed section does not stop the other open sections | US3, SC-005 |
| When every research section is closed, the later run searches none of them | US3, SC-006 |
| Newly shown results still have a source and date | US3, SC-005 |
| Discarding Layoffs on one job does not stop a later job from researching Layoffs | Edge case |

## 2. Manual run

1. Start the backend and frontend with a throwaway data folder, separate from the usual local servers.
2. Save a job and finish Research and drafts.
3. If Layoffs is Nothing found, discard it. Run Research and drafts again. Confirm Layoffs stays discarded and the run log does not search Layoffs again.
4. On another job, approve an empty research section. Run Research and drafts again. Confirm that section stays approved and empty, and is not searched again.
5. Leave one section waiting. Run Research and drafts again. Confirm the waiting warning still appears and that waiting section is searched again.
6. Confirm a newly shown result still has a source link and a date.
7. Confirm drafts, fit, EDD, People, and Money still open as before.

## 3. Compatibility

Open a job researched before this feature. Confirm approved research still shows. Confirm a later job at the same company can still reuse recent company research that the later job has not closed.
