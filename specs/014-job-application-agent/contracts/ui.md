# UI Contract: Job Application Agent

The agent lives inside Jobs. It follows `docs/design/DESIGN.md` and reuses the shared Panel, Field, Button, and StatusMessage components and the Jobs table and stacked-cell styles. Every control is reachable at 375px and 1440px. Nothing in the agent UI submits, sends, posts, or signs in.

When `GET /api/jobs/agent/status` says writing is not set up, Prepare and the agent panel show "The job agent is not set up. You can still add and edit applications by hand." When writing is set up but search is not, Research and drafts is disabled with "Web search is not set up."

## Prepare on the Applications tab

- A Prepare panel sits above the application list. It has a text box labeled "Job link or job description" and a Prepare button.
- A value starting with `http://` or `https://` is sent as a link. Anything else is sent as text.
- While Prepare runs, the button shows "Preparing…" and is disabled. A Cancel button stops waiting and keeps nothing.
- When the link cannot be read, the page says "We couldn't read that link. Paste the job description text instead." The text box is cleared for pasting, and nothing is saved.
- When fields are ready, the existing application form opens filled in. Each field that was not found is empty and shows a "Not found" flag that does not rely on color alone. A note says "Check these fields. Nothing is saved until you confirm."
- Confirm saves through the existing application rules, including the duplicate warning, and links the Prepare run. Discard closes the form and saves nothing.
- Prepare on an open application, from its detail, shows a table of Field, Saved, and Prepared for fields that differ. Each row has a Use prepared value checkbox. Only checked values are saved, and only when the user confirms.
- The Prepare log is reachable from a "What the agent did" link and shows "0 of 15 searches used".

## Agent panel in application detail

Shown below People at this company.

### Run controls

- A Research and drafts button, with a Resume version choice that starts at the application's version, or the main version.
- When waiting items exist, clicking it first asks: "This will replace N waiting items, including ones you edited. Approved items stay." The user can start the run or go back.
- When the resume file has no readable text, a "Paste your resume text for this run" box appears. When there is no resume, the page links to the Resumes tab.
- While a run is running, the panel shows "Researching… N of 15 searches used", the latest log step, and a Cancel button. The page keeps polling, and the state is shown again after the user leaves and comes back.
- When a run stops at the search limit or time limit, a StatusMessage says which sections are incomplete and why.

### Sections, in this order

1. **Referral requests**: one card per matching person, in name order, before the recruiter section. Each shows To: name, the draft text, and Approve, Edit, Discard. Approved requests have Copy.
2. **Resume comparison**: Strong matches, Gaps, and Suggested wording lists. Each match and wording shows the resume text it comes from as a quote, and the resume version name.
3. **Cover letter**: the draft text, at most one page. Approve, Edit, Discard. Approved letters have Copy, Download Word, and Download PDF.
4. **Company research**: What it does, Recent news, Size, Layoffs. Each fact shows its source as a link that opens in a new tab, and its date as "Published {date}" or "Date read {date}". A topic with nothing shows "Not found". Approve or Discard per topic.
5. **Interview reports**: each labeled "Personal report", with summary, date or "Date not shown", source link, and "Other role at this company" when it is not for this role. "Not found" when empty.
6. **Recruiter**: name, title, and source link per lead. A lead from a search result shows "From search results; page not opened". "Not found" when empty. No email is ever shown.
7. **Practice questions**: after an Interview change. Each question shows "Based on: job description", "resume", or "interview report", and any hint quotes the resume. Approve, Edit, Discard, and "Get new questions".

### Items

- Waiting items show a "Waiting for approval" label. Approved items show "Approved". Discarded items are hidden.
- A draft that failed the claim check shows "This draft could not be written from the resume alone." or "Too long for one page." It offers only Discard.
- Edit turns the draft into a text box with Save and Cancel. Saved edits stay waiting until approved.
- Copy writes the draft with the user's name and contact details filled in and shows "Copied".

### Suggestions

- After a change to Applied: "Follow up on {date}?", with a date field starting at the suggested date, any note such as "7 days after the date applied is already past, so today is suggested.", and Add to Calendar and Dismiss buttons.
- After a change to Interview: "Add the interview to Calendar?", with Date, Time, Interviewer, and Location or link fields, all required, and Add to Calendar and Dismiss buttons. A missing field shows the error and adds nothing.

### Log

- "What the agent did" lists runs newest first, with kind, start time, state, and "N of 15 searches used". Opening a run lists each step with its time, for example "Searched: …", "Read page: link", "Skipped page: link (needs sign-in)", "Used search result: link", "Made draft: Cover letter", "Check failed: …", and "Stopped: time limit".

## States

- Loading: each section shows a loading message while the agent summary loads.
- Empty: before any run, the panel says "No research yet. Click Research and drafts to start."
- Errors: request failures show a StatusMessage error and keep what is already on the page.

## Layout

- At 1440px, research and reports use a two-column card grid. At 375px, everything stacks in one column, and buttons wrap.
- Long links and quotes wrap with `overflow-wrap: break-word`.
