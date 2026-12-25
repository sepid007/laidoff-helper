# Research: Money Runway

## Where the runway is calculated

- **Decision**: Calculate the runway in backend Python. The frontend saves Money details and displays the returned weeks, dates, and short weeks. Known-answer tests run with pytest.
- **Rationale**: The spec requires the same entered numbers to produce the same weeks covered, run-out date, and short weeks, and it requires tests for benefits ending, late severance, and zero income. One calculator keeps those answers in one place. The model is not used for this calculation.
- **Alternatives considered**: Calculating in the browser, and asking the model for the runway. Browser calculation would split the tested rules from the saved records. A model calculation would break the rule that the runway uses the entered numbers only.

## Week and runway rules

- **Decision**: A week starts on Monday and ends on Sunday. The runway starts on the Monday of the current local week. The user chooses a whole number of weeks, at least 1. Each week starts with the balance carried from the week before. The first week starts with current savings. Income dated in that week is added first: severance payments, other income, and unemployment when that result includes it. Then must-pay bills and spendings counted in the runway and not confirmed as cut are subtracted. A week is short when that ending balance is below zero. The ending balance is carried forward, including a deficit.
- **Rationale**: The spec places money and bills by week, and late severance must not help earlier weeks. Adding income before that week's bills gives one stable order for known answers. Carrying the balance lets a later week still fall short, and lets later income recover a later week.
- **Alternatives considered**: Spreading each bill evenly across weeks, and stopping the calculation at the first short week. Even spreading would hide the week a bill is actually due. Stopping early would hide later short weeks the spec asks to show.

## Weeks covered and the run-out date

- **Decision**: Weeks covered is the number of weeks before the first short week, or the chosen week count when no week falls short. When the first week falls short, the run-out date is the Sunday before the runway starts. When money runs out after at least one covered week, the run-out date is the Sunday of the last covered week. When no chosen week falls short, Money says the money does not run out in those weeks and shows no run-out date.
- **Rationale**: These are the clarified rules. A week ends on Sunday, so the last day the money still covered is that Sunday.
- **Alternatives considered**: Showing the Monday the money runs out, and showing the last day of the chosen period when money lasts. Both would disagree with the clarified run-out date.

## Unemployment in the two results

- **Decision**: Calculate the runway twice from the same saved details. One result adds the weekly unemployment amount once in each calculated week that overlaps the start date through the end date. The other result leaves unemployment out entirely. Weeks after the end date do not include unemployment.
- **Rationale**: Unemployment is not guaranteed, so both results are required. A weekly amount belongs to a week the benefit window touches.
- **Alternatives considered**: Showing only the result with unemployment, and adding unemployment only when the whole week is inside the benefit dates. The first hides the unguaranteed case. The second drops a week the user is still inside the benefit dates.

## Bill and spending recurrence

- **Decision**: A bill or spending repeats from its due date or payment date. Weekly repeats every 7 days. Every two weeks repeats every 14 days. Monthly repeats on the same day of the month, or on the last day of a shorter month. Yearly repeats on the same month and day, and February 29 uses February 28 in a year that is not a leap year. Twice a month uses the anchor day, clamped to the month end, and that day plus 15 days, also clamped to the month end. Occurrences before the runway starts are left out. Occurrences inside the chosen weeks are charged in the week that contains that date.
- **Rationale**: The spec stores one due date and one frequency. These rules turn that pair into the weeks that must be paid, including months that do not have a 31st.
- **Alternatives considered**: Charging every bill once in the first week, and treating twice a month as the 1st and the 15th. A single charge would miss later due dates. Fixed calendar days would ignore the due date the user entered.

## Spending payment date

- **Decision**: Each spending also stores the date it is next paid. The form asks for that date and starts it on the Monday of the current week. Counted spendings use the same recurrence rules as bills.
- **Rationale**: The runway is week by week. A spending that counts in the runway needs a date so the calculator can place it in a week. The monthly savings amount does not use this date.
- **Alternatives considered**: Charging every counted spending in the first week, and converting counted spendings to a weekly average. Both would make a short week depend on an amount the user did not say was due that week.

## What-if changes

- **Decision**: A what-if is sent with the runway request and is not written to saved bills. Changing a bill can change its amount, due date, frequency, lender, or must-pay or can-wait choice for that calculation only. Pausing or removing a bill leaves it out of that calculation. Clearing the what-if calculates from the saved bills again.
- **Rationale**: The spec asks to see the new runway while the saved bills stay unchanged.
- **Alternatives considered**: Saving the change and then undoing it. An undo can fail and would change the saved bill the user asked to keep.

## Spending cuts and monthly savings

- **Decision**: Marking a spending can-cut does not change the runway. Confirming a cut saves that spending as cut. A confirmed cut leaves the runway only when that spending was counted in the runway. Monthly savings use the entered amount and frequency: weekly times 52 divided by 12, every two weeks times 26 divided by 12, twice a month times 2, monthly as entered, and yearly divided by 12. Money lists can-cut spendings with each monthly amount. Confirmed cuts are included in the shown savings. A cut does not contact the provider.
- **Rationale**: These are the clarified spending rules. The conversion is fixed so a known cut amount has one monthly answer.
- **Alternatives considered**: Removing a spending as soon as it is marked can-cut, and showing savings across the chosen weeks. Both were rejected in clarification.

## Document text and suggestions

- **Decision**: The user can upload a new Money document or choose an existing termination file. Both use the existing file types and the 10 MB limit. Text is read locally from `.txt`, and from `.rtf` and `.odt` with the Python standard library. PDF text is read with `pypdf`. Word `.docx` text is read with `python-docx`. Images, old `.doc` files, scanned PDFs, and any file with no usable text produce no suggestions. Money then says it found no amounts to suggest. No OCR library is added. The model may suggest an amount only with a source line that appears in the extracted text. Suggestions are returned to the page and are not saved until the user confirms one. Confirming writes that amount to the matching Money field. A new bill or spending is saved only when its other required fields are also present.
- **Rationale**: Suggestions need a source line, so the helper needs the document text. `pypdf` and `python-docx` are supporting libraries for text that the standard library cannot read. They are not application frameworks. OCR would add a heavier local tool the spec does not require.
- **Alternatives considered**: Sending the original file to the model, and adding Tesseract for scans and images. Sending the file would skip local redaction of extracted text. OCR is outside the simple local setup chosen for this feature.

## Model, key, and tests

- **Decision**: Suggestions, explanations, and hardship drafts call OpenAI Chat Completions with `gpt-6-luna`, using the Python standard library. The request sets `reasoning_effort` to `none` and does not send `stop`. The key is `OPENAI_API_KEY` in the local `.env` file. `.env.example` gets an empty placeholder. Tests replace the model call with a fake and do not use the network. When the key is missing, those three helps say they are not set up. The runway, spending questions, and what-if still work.
- **Rationale**: `gpt-4o-mini` shuts down on January 14, 2027, so it is not a safe choice. `gpt-6-luna` is the current low-cost text model, at $0.10 per million input tokens and $0.50 per million output tokens on the standard tier. The existing email helper already calls an HTTP API with the standard library and a fake in tests. No OpenAI SDK is added.
- **Alternatives considered**: `gpt-4o-mini`, a larger GPT-6 model, and the OpenAI Python SDK. The retiring model would stop working soon. A larger model costs more than these short writing tasks need. An SDK is an extra dependency for one HTTP request.

## Account numbers

- **Decision**: Before any suggestion, explanation, or hardship request, hide account numbers in the text that will be sent. Hide a run of 6 or more digits, including digits separated by spaces or hyphens, when that run is not a date or a dollar amount. Also hide the value after labels such as account, account number, and acct. The saved Money details stay unchanged. Tests check that the fake model does not receive the account number.
- **Rationale**: The spec requires account numbers to be hidden before the model is called. Dates and dollar amounts must remain readable so suggestions and drafts can use them.
- **Alternatives considered**: Hiding every number, and asking the model to ignore account numbers. Hiding every number would remove the amounts and dates the model is allowed to use. Asking the model to ignore them would send the account number first.

## Explanation and hardship checks

- **Decision**: An explanation request sends only the calculated result: weeks covered, run-out date or the message that money does not run out, short weeks, and whether unemployment was included. After the reply, every amount and date in the explanation must already appear in that calculated result. If the check fails, Money does not show the explanation. A hardship draft may use the profile name, the chosen bill's lender, amount, due date, and frequency, and the reason, request, and length of time the user entered. The same amount-and-date check rejects a draft that adds a fact the user did not provide. The user can edit the draft and keep the edited text. There is no send action.
- **Rationale**: The spec requires the explanation to use only calculated numbers, and the draft to use only facts the user provided. A check after the reply catches a model that adds a number or date.
- **Alternatives considered**: Showing the model reply with no check, and writing the letter from a fixed template with no model. An unchecked reply can add a number. A fixed template can still be offered only as the user's own edited text; the planned path uses the model and then checks the facts.

## Money storage and access

- **Decision**: Save Money details in the existing SQLite database. Amounts are stored as whole cents. Money uses the same profile gate as the other personal sections: a saved profile with a name is required. The page adds `#money` and shows only the Money section.
- **Rationale**: The app already keeps one local user's records in SQLite and already requires a profile before personal sections. Whole cents keep repeated week math exact.
- **Alternatives considered**: Saving Money only in the browser, and storing dollar amounts as floating-point numbers. Browser-only storage would not match the rest of the app. Floating-point amounts can drift across many weeks.
