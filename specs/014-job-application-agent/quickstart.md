# Quickstart: Job Application Agent

## Prerequisites

- Local backend on `http://127.0.0.1:8000` and frontend on `http://127.0.0.1:5173`
- A saved profile with a name, email, and contact information
- At least one resume version in Jobs > Resumes, saved as PDF or Word
- A person in People whose company matches a test company
- In the local `.env`, which is never committed:
  - `OPENAI_API_KEY` for the writing service (already used by Money)
  - `TAVILY_API_KEY` for web search. Create one in the Tavily dashboard. Jobs research uses basic search, which costs 1 credit.

No new package is needed. `python-docx` and `pypdf` are already installed.

## Run

Add `TAVILY_API_KEY=` to `.env.example`, set the real key in `.env`, and restart the backend so the new tables and routes load. Automated tests use fake search results and do not spend Tavily credits.

## Validate

1. Open Jobs > Applications. Paste a public job link and click Prepare. Confirm the form fills, missing fields show Not found, nothing is saved yet, and the log says 0 of 15 searches used. See [contracts/ui.md](./contracts/ui.md).
2. Paste a LinkedIn job link or a link that needs a sign-in. Confirm the page asks for pasted text and saves nothing. Paste the text and confirm the fields fill.
3. Edit one field and confirm. Confirm the application is saved as Saved with your edit. Prepare the same posting again and confirm the duplicate warning.
4. Open the application and click Research and drafts. Confirm the panel shows progress and searches used, and that leaving and returning to Jobs shows the same run.
5. When it finishes, confirm:
   - The referral request to the matching person appears first and is addressed to them.
   - Each strong match and suggested wording quotes your resume, and skills not in the resume appear only as gaps.
   - The cover letter fits one page and adds no skill, employer, title, date, or number not in the resume.
   - Each research fact, interview report, and recruiter lead has a source link and a date, or says Not found.
   - Interview reports are labeled Personal report. Recruiter leads show only name, title, and link, with no email.
   - The log lists each search and page, and uses no more than 15 searches.
6. Approve the cover letter. Copy it and download Word and PDF. Confirm each is one page with your name and contact details.
7. Edit a waiting referral request, then click Research and drafts again. Confirm the warning counts the waiting items. Start the run and confirm the approved cover letter stays, the waiting items are replaced, and both logs remain.
8. Start a run and cancel it. Confirm it stops, keeps its log, and approves nothing.
9. Change the status to Applied with a date 10 days ago. Confirm the follow-up suggests today and says why. Approve and confirm a Calendar reminder at 9:00. Change another application to Applied, dismiss the suggestion, and confirm no reminder and no repeat suggestion.
10. Change the status to Interview. Confirm practice questions appear with what each is based on. Try to add the event without an interviewer and confirm it is blocked. Fill every field and confirm the Calendar Interview event appears with a 1 hour reminder.
11. Remove `TAVILY_API_KEY` and restart. Confirm Research and drafts says "Web research is unavailable", and that Prepare, the fit score, and drafting still work. Remove `OPENAI_API_KEY` too and confirm the agent says it is not set up and adding applications by hand still works.
12. Check the agent at 375px and 1440px, and confirm loading, empty, and error states.

## Automated tests

Run backend tests with pytest from the repository root. Tests replace the writing service, the search service, the page reader, the clock, and the thread starter, so no test uses the network. Cover:

- Prepare from a link, a JSON-LD posting, pasted text, an unreadable link, and against a saved application with differences, with 0 searches.
- Contact details removed from text sent out, no profile name or email in any search, and placeholders filled on read and download.
- Comparison quotes checked against the resume, the claim check failing drafts with invented numbers or skills, and the one-page limit.
- Research grouping, dates and date-read labels, the 12-month filter, conflicting sources both kept, and Not found.
- Interview report labels and missing dates. Recruiter leads with no email, the search-result fallback for blocked LinkedIn pages, and Not found.
- Referral requests first, in name order.
- The search limit stopping at 15 with a lowered test limit, the time limit, cancel, startup recovery of running runs, and one research run at a time.
- A posting containing instructions to email, apply, or search for something else changes no search, link, or action.
- Rerun replacement and the waiting count. Approve, edit, and discard rules. Word and PDF downloads are one page with contact details.
- Follow-up and interview suggestions per status change, the today fallback, no repeat after dismiss, and Calendar events only on approve.

Run frontend tests with Vitest from `frontend/`. Cover the Prepare flow and Not found flags, the unreadable-link message, the difference table, the agent panel sections and their order, polling and cancel, the rerun warning, approve, edit, discard, copy and downloads, check-failed drafts, suggestions with required fields, the log, not-set-up messages, and loading, empty, and error states.
