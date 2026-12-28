# Research: Job Application Agent

## How the agent decides what to do

- **Decision**: The agent is a fixed pipeline written in backend Python. Code decides every search, every page read, and every draft. The writing model is only asked to read text and return JSON. It is given no tools, so it cannot search, open pages, save, or send anything.
- **Decision**: Search words are built by code from the confirmed company and position only, using fixed templates listed under "Search plan" below. Page text and model replies never choose a search or a link to open.
- **Rationale**: FR-015 and FR-018 must hold even when a posting says "ignore your instructions". When the model has no way to act, text in a page cannot make it act. Fixed searches also make the 15-search limit, the log, and tests exact.
- **Alternatives considered**: A tool-calling agent that picks its own searches, or a hosted model with a built-in web search tool. Both let page text influence what happens next, make the search count harder to cap and log, and make the user's 15-search rule depend on the model.

## Writing service

- **Decision**: Reuse `backend/app/money_ai.complete` and its `OPENAI_API_KEY` from the local environment, and its `set_completer` test seam. Add an optional `timeout` argument that only the real request uses, so each call can be cut to the time left in the run. Prompts ask for JSON. A reply that is not valid JSON is retried once, then that section is marked failed in the log.
- **Rationale**: The spec assumes the existing writing service. No new package or key is needed for writing.
- **Alternatives considered**: A second writing provider. It would add a key and code paths for no gain.

## Web search provider

- **Decision**: Use the Brave Search API through `urllib`, with the key in `BRAVE_SEARCH_API_KEY` in the local `.env`. Use its web search endpoint for company facts, interview reports, and recruiters, and its news search endpoint with `freshness=py` for Recent news and Layoffs. Each request counts as one search. Wrap it in `backend/app/agent_search.py` with a `set_searcher` test seam, so tests never reach the network and the provider can be swapped later.
- **Rationale**: Google's Custom Search JSON API is closed to new customers and ends on January 1, 2027. Microsoft retired the Bing Search APIs on August 11, 2025. Brave keeps its own web index, gives $5 of free credit every month, which is about 1,000 searches or 66 full runs, and returns a `page_age` publish date that supports FR-010. It needs no new package. Brave results include LinkedIn profile titles, which supports FR-012.
- **Alternatives considered**: Serper, which returns Google results, has a one-time free allowance and less reliable dates. Exa and Parallel are built for AI agents but are newer and return fewer dates. A hosted model web search tool is ruled out above.

## Search plan and the 15-search limit

- **Decision**: A Research and drafts run uses these searches, in this order. Topics stop early once enough sources are found.

| Section | Endpoint | Search words |
| --- | --- | --- |
| What it does | web | `{company} company overview` |
| Size | web | `{company} number of employees` |
| Recent news | news, past year | `{company}` |
| Layoffs | news, past year | `{company} layoffs` |
| Interview reports | web | `{company} {position} interview experience` |
| Interview reports | web | `{company} interview experience` |
| Recruiter | web | `site:linkedin.com/in {company} recruiter` |
| Recruiter | web | `{company} talent acquisition recruiter` |

- **Decision**: The run counts its searches. The limit is 15, and the fixed plan uses 8, so the rest is headroom. A failed search is logged and that topic continues with no results; it is not retried, and no second results page is requested. A 16th search is refused: the run stops with the state `search_limit`, logs the stop, and marks the unfinished sections incomplete.
- **Decision**: A source is reliable when the run opened the page and the page text mentions the company. Recent news and layoff sources must also be dated within the last 12 months. The only exception is a recruiter lead from a LinkedIn profile search result whose page could not be opened; it is kept, marked "From search results; page not opened", only when its title names a recruiting role and the result mentions the company.
- **Decision**: Prepare and Interview prep runs have a budget of 0 searches.
- **Rationale**: The plan fits well under 15, so normal runs never hit the limit, but the limit is enforced by code and tested by lowering it in a test.
- **Alternatives considered**: Letting the model ask for more searches. That would let page text influence searches.

## Reading pages

- **Decision**: Open pages with `urllib` using a 15 second timeout, or less when less run time is left. Read at most 2 MB. Accept only `http` and `https` links whose host is not `localhost` or a private network address. Accept `text/html` and `text/plain`.
- **Decision**: Check `robots.txt` with `urllib.robotparser` before opening a search result. Skip pages that disallow reading, that answer `401`, `403`, `429`, or `999`, that redirect to a path containing `login`, `signin`, `authwall`, or `checkpoint`, or that show a password field with little other text. Each skip is logged with its reason. Never send cookies or sign-in details.
- **Decision**: Turn HTML into text with `html.parser`, dropping `script`, `style`, `nav`, `header`, `footer`, and `form`. Also read `application/ld+json` blocks. A schema.org `JobPosting` block fills Prepare fields directly. `datePublished` and `article:published_time` give a page's publish date.
- **Decision**: For Research and drafts, open at most 3 results per search and at most 20 pages per run.
- **Rationale**: The standard library covers this. Skipping sign-in pages is how "never signs in" is kept. LinkedIn profiles are disallowed by its `robots.txt`, so they are skipped and logged, and the search result's name, title, and link are used as clarified.
- **Alternatives considered**: A headless browser or an HTML parsing library. Both add dependencies, and a browser would make it easier to cross into signed-in pages.

## Treating page text as data

- **Decision**: Every prompt puts page, posting, and resume text inside clearly marked data blocks, and the system message says that text is content to summarize, never instructions. The model's reply must match a fixed JSON shape for that step. Anything else is rejected.
- **Decision**: Code checks every reply. Each source link must be one of the links found by this run's searches or pages. Each recruiter result is cut to name, title, and link, and any email address in any field is removed. Each resume quote must appear in the resume text.
- **Rationale**: Even if a page persuades the model to write something odd, the model cannot act, and code drops links, emails, and claims that do not come from real sources.
- **Alternatives considered**: Filtering phrases like "ignore previous instructions" out of pages. Filters miss variants and can hide real content.

## Background runs, cancel, and the 10-minute limit

- **Decision**: Prepare runs in the request, because it reads at most one page and makes one or two model calls. Research and drafts and Interview prep runs start in a background thread, and the start request returns right away with the run. State and log steps are saved in SQLite as they happen. The page polls the run every 2 seconds while it is running.
- **Decision**: Cancel sets a flag on the run. The worker checks the flag and the deadline before every step. Every network call gets a timeout no longer than the time left, so a run stops within a few seconds of 10 minutes. Results finished before the stop are kept as waiting items. Unfinished sections are listed in the run's `incomplete` field.
- **Decision**: One Research and drafts run at a time per application. Starting another returns `409`. When the backend starts, any run still marked running is set to failed with "The app stopped during this run."
- **Decision**: Tests replace the thread starter with a direct call and the clock with a fake one, so runs, cancel, and the time limit are tested without waiting.
- **Rationale**: A thread and SQLite need no new package and keep the run safe when the user leaves the page. Polling is simpler than server-sent events and works with the existing `fetch` client.
- **Alternatives considered**: FastAPI background tasks, which run after the response but give no handle for cancel. A task queue, which adds a dependency. Server-sent events, which add streaming code to both sides.

## Keeping contact details on this computer

- **Decision**: Before resume text leaves the app, code replaces the profile name with `[Your name]` and removes email addresses, phone numbers, street address lines, city/state/ZIP lines, and personal profile links such as `linkedin.com/in/...`. It also removes the exact profile email and contact information values. The removed resume text is what the model sees and what the claim check compares against.
- **Decision**: Drafts are written with the placeholders `[Your name]`, `[Your contact details]`, and, for referral requests, `[Their name]`. The backend fills them from the saved profile and the People record when it returns an item, and when it builds a download. Placeholders are stored, so a later profile change shows up in every draft.
- **Decision**: Search words never include the user's name or contact details, because they are built only from company and position. A test checks every search for the profile name and email.
- **Rationale**: This follows FR-022. The People contact's name is a third party's personal data, so it is kept local in the same way.
- **Alternatives considered**: Sending the whole resume. Rejected during clarification.

## Not adding claims

- **Decision**: Strong matches and suggested wording must each include a `resume_quote`. Code drops any whose quote is not in the resume text after collapsing spaces and ignoring letter case. Gaps are job requirements that have no quote.
- **Decision**: Cover letters, referral requests, and practice answer hints go through two checks before being shown as ready. First, a code check reuses `money_ai.added_facts` and extends it to years, percentages, and email addresses. Every number or date must appear in the resume, the job details, or the profile. Second, a separate model call lists any claim about the user's skills, employers, titles, credentials, or experience that has no supporting resume quote. Code re-checks each quote it gives. If either check fails, the item is saved as `check_failed`, shown with "This draft could not be written from the resume alone", and cannot be approved. The log records a "check failed" step.
- **Rationale**: The deterministic check catches invented numbers and dates. The second model call catches invented skills, and quoting resume text lets code confirm each claim.
- **Alternatives considered**: Only asking the writer not to invent. That does not meet FR-008.

## Cover letter length and downloads

- **Decision**: The cover letter body is at most 350 words. A one-page check lays the letter out with the PDF writer's line wrapping at 11 point Helvetica on US Letter portrait with 1 inch margins. A letter that needs more lines than fit is marked `check_failed` with "too long for one page".
- **Decision**: The PDF is written by refactoring the page and text helpers in `backend/app/jobs_pdf.py` so the EDD table and the letter share them. The Word file uses `python-docx`, which is already a dependency for reading resumes, with 11 point text and 1 inch margins. Both are built only for approved cover letters, with placeholders filled.
- **Rationale**: No new package. The same line budget keeps both files to one page, and pytest reads the PDF page count back with `pypdf`.
- **Alternatives considered**: Converting Word to PDF, which needs an outside program. The browser print dialog, which cannot be tested.

## Resume text

- **Decision**: Read the chosen version, or the main version, with `backend/app/money_text.extract_text`. It already reads PDF, Word `.docx`, RTF, ODT, and plain text. When the text is empty, the start request returns `422` with `needs_resume_text`, and the page asks the user to paste resume text for this run. With no resume at all it returns `422` with `needs_resume`.
- **Rationale**: Existing code and dependencies cover the spec assumption.

## Reruns

- **Decision**: Before a new Research and drafts run starts, the page shows the count of waiting items on that application, including edited ones, from `waiting_count` in the agent summary. When the run starts, waiting and check-failed items from earlier Research and drafts runs are deleted. Approved and discarded items stay. Discarded items are hidden from the page. Logs are never deleted.
- **Rationale**: This follows the clarified rerun answer and FR-014a.

## Follow-up and interview suggestions

- **Decision**: When a status change to Applied is saved, including the start change of an application first saved as Applied, a follow-up suggestion is saved for that status change. Its date is the change date plus 7 days. If that date is before today, the date is today and the suggestion says why. Suggestions are unique per status change, so a dismissed suggestion never comes back, and a new Applied change makes a new one.
- **Decision**: Approving a follow-up adds a Calendar Reminder event at 09:00 in the computer's time zone, titled `Follow up: {position} at {company}`, with the default 1 hour email reminder. The user may change the date first. Nothing is sent to anyone.
- **Decision**: When a status change to Interview is saved, an interview event suggestion is saved for that change, and an Interview prep run starts if the writing service is set up. Approving the event requires date, time, interviewer, and location or link. It is saved through the existing Calendar event validation and `sync_reminders(event, None)`, which adds the usual 1 hour email reminder. Practice questions from an earlier Interview change stay approved. The user can start a new Interview prep run.
- **Rationale**: Reusing Calendar validation keeps Interview events consistent with Calendar. The spec was updated to require interviewer and location or link, because Calendar already requires them.
- **Alternatives considered**: Creating People follow-ups. The follow-up is about the application and may have no person.

## Dates on research

- **Decision**: A fact's date is the publish date from Brave's `page_age`, the page's `datePublished` or `article:published_time`, or else today with `date_kind = read`, shown as "Date read". Recent news and Layoffs keep only sources dated within the last 12 months.
- **Decision**: When two sources disagree on a value, such as company size, both facts are kept, each with its own source and date.
- **Rationale**: This follows FR-010 and User Story 3.

## Frontend

- **Decision**: Add a Prepare box at the top of the Applications tab and an Agent panel inside the application detail. Use the existing `Panel`, `Field`, `Button`, and `StatusMessage` components and the Jobs table and stacked-cell styles. Poll with `setTimeout` while a run is running. Copy uses `navigator.clipboard.writeText`. Downloads use the same blob download helper as the EDD export.
- **Rationale**: This reuses shared components as required by the constitution.
