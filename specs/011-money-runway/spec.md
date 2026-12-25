# Feature Specification: Money Runway

**Feature Branch**: `011-money-runway`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "Money section: runway calculator and hardship letters. Add Money to the nav bar. It shows only its own section. The user enters savings, severance (after tax, with pay dates), unemployment (weekly amount, start and end dates), other income, and bills (amount, due date, how often, lender, must-pay or can-wait). Calculate week by week using code only, never an LLM. Show weeks covered, the date money runs out, and any week that falls short. Show results with and without unemployment, since it isn't guaranteed. What-if: change, pause or remove a bill and see the new result without changing the saved data. The LLM can suggest amounts from an uploaded document. Show the source line, and save nothing until the user confirms. The LLM can explain the results using only the calculated numbers. Draft a hardship request for a chosen bill: reason, what is being asked (pause, lower payment, waived fee) and for how long. Never invent facts. The user edits and sends it themselves. Hide account numbers before calling the AI model. Show Estimate only, not financial advice. Test the calculation with known answers, including benefits ending, late severance and zero income. Not included: bank connections, sending letters, investment advice. Also ask for any subscriptions and spendings that can be cut, or ask questions to find where the spending is and help with cutting and saving money."

## Clarifications

### Session 2026-12-23

- Q: Should can-wait bills be included in the runway, left out, or shown as a separate result? → A: Include only must-pay bills in the runway. Can-wait bills are saved and shown, and they do not change the runway.
- Q: Which other-income details are required? → A: Each other-income item has an amount and the date it arrives. The user can add more than one.
- Q: Should Money accept a new upload, an existing termination file, or both? → A: Both. The user can upload a new document in Money or choose an existing termination file.
- Q: When you confirm that a spending item is cut, should that cut also change the runway result? → A: The user chooses, for each spending, whether it counts in the runway. A confirmed cut removes that spending from the runway only if it was counted there.
- Q: If the money does not run out, how far ahead should Money calculate the runway? → A: The user chooses how many weeks to calculate.
- Q: When Money shows how much a cut would save, should that savings be a monthly amount, a yearly amount, or the savings over the weeks you chose to calculate? → A: Show the savings as a monthly amount.
- Q: When the money runs out, which date should Money show? → A: The last day of the last week the money still covered.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See how long the money lasts (Priority: P1)

The user opens Money, chooses how many weeks to calculate, and enters savings, severance after tax with pay dates, unemployment with a weekly amount and start and end dates, other income, and bills. Each other-income item has an amount and the date it arrives. Each bill has an amount, due date, how often it is due, a lender, and whether it must be paid or can wait. The helper calculates the runway week by week from savings, income, must-pay bills, and spendings the user chose to count in the runway, and shows weeks covered, the date money runs out, and any week that falls short. Results appear both with unemployment and without it.

**Why this priority**: The runway calculation is the core of the Money section.

**Independent Test**: Enter a known set of savings, income, and bills, and confirm the weeks covered, run-out date, and short weeks match the known answers, both with and without unemployment. Confirm a can-wait bill does not change that result.

**Acceptance Scenarios**:

1. **Given** the LaidOff Helper page, **When** the user chooses Money, **Then** only the Money section is shown.
2. **Given** Money is open, **When** the user saves the number of weeks to calculate, savings, severance, unemployment, other income, and bills, **Then** those values are kept and shown again later.
3. **Given** saved Money details, **When** the runway is calculated, **Then** the helper calculates only the number of weeks the user chose and shows weeks covered, the date money runs out, and any week that falls short.
4. **Given** unemployment details, **When** the results are shown, **Then** one result includes unemployment and one result leaves unemployment out.
5. **Given** a bill marked can-wait, **When** the runway is calculated, **Then** that bill is shown in the saved bills and is left out of the runway.
6. **Given** the same saved details, **When** the runway is calculated twice, **Then** both results match, because the calculation uses the entered numbers only.
7. **Given** Money is open, **When** the user looks at the results, **Then** the page shows `Estimate only, not financial advice.`

---

### User Story 2 - Try a bill change without saving it (Priority: P1)

The user changes, pauses, or removes a bill as a what-if and sees the new runway. The saved bills stay as they were.

**Why this priority**: The user asked to try a bill change without changing the saved data.

**Independent Test**: Pause one must-pay bill, confirm the runway changes, then leave the what-if and confirm the saved bill is unchanged.

**Acceptance Scenarios**:

1. **Given** saved bills, **When** the user changes a bill amount in a what-if, **Then** the runway updates and the saved bill amount stays the same.
2. **Given** saved bills, **When** the user pauses a bill in a what-if, **Then** that bill is left out of the what-if runway and remains in the saved bills.
3. **Given** saved bills, **When** the user removes a bill in a what-if, **Then** that bill is left out of the what-if runway and remains in the saved bills.
4. **Given** a what-if result, **When** the user clears the what-if, **Then** the runway returns to the saved details.

---

### User Story 3 - Find spending that can be cut (Priority: P1)

The user answers questions about subscriptions and other spending. Money asks where the money goes, including subscriptions, memberships, dining out, shopping, transportation, and other spending. The user records each spending with a name, amount, and how often it is paid, marks whether it can be cut, and chooses whether it counts in the runway. Money shows which items can be cut and how much those cuts would save each month. A confirmed cut removes that spending from the runway only if the user chose to count it there.

**Why this priority**: The user asked Money to ask about subscriptions and spending that can be cut, and to help find savings.

**Independent Test**: Answer the spending questions, mark one subscription as can-cut, count it in the runway, and confirm Money shows that item and the savings from cutting it. Confirm the saved runway does not change until the user confirms the cut, and that confirming the cut then removes that spending from the runway.

**Acceptance Scenarios**:

1. **Given** Money is open, **When** the user starts the spending questions, **Then** Money asks about subscriptions, memberships, dining out, shopping, transportation, and other spending.
2. **Given** a spending answer, **When** the user saves it, **Then** Money keeps the name, amount, how often it is paid, whether it can be cut, and whether it counts in the runway.
3. **Given** one or more spendings marked can-cut, **When** the user reviews savings, **Then** Money lists those items and the monthly amount that cutting them would save.
4. **Given** a spending marked can-cut, **When** the user has not confirmed a cut, **Then** the saved spending and the runway stay unchanged.
5. **Given** a spending marked can-cut, **When** the user confirms the cut, **Then** that spending is saved as cut and the shown savings include it.
6. **Given** a spending the user chose to count in the runway, **When** the user confirms that cut, **Then** the runway no longer includes that spending.
7. **Given** a spending the user chose to leave out of the runway, **When** the user confirms that cut, **Then** the runway result stays the same.

---

### User Story 4 - Review suggested amounts from a document (Priority: P2)

The user uploads a document in Money or chooses an existing termination file. The helper can suggest amounts from that document. Each suggestion shows the source line. Nothing is saved until the user confirms.

**Why this priority**: Suggestions can save typing, but the user asked that nothing be saved until they confirm.

**Independent Test**: Use a new upload and an existing termination file, each with a known amount and source line. Confirm each suggestion shows that line, reject one, and confirm the saved Money details did not change. Then confirm a suggestion and confirm it is saved.

**Acceptance Scenarios**:

1. **Given** a new upload or an existing termination file with a money amount, **When** the helper suggests that amount, **Then** the suggestion shows the source line from the document.
2. **Given** a suggestion, **When** the user has not confirmed it, **Then** the saved Money details stay unchanged.
3. **Given** a suggestion, **When** the user confirms it, **Then** that amount is saved to the matching Money field.
4. **Given** a suggestion, **When** the user rejects it, **Then** that amount is not saved.
5. **Given** a document that contains an account number, **When** the helper asks for suggestions, **Then** the account number is hidden before the document is sent for suggestions.

---

### User Story 5 - Read an explanation of the results (Priority: P2)

The user asks for an explanation of the runway. The explanation uses only the calculated numbers.

**Why this priority**: The user asked for an explanation that stays tied to the calculated results.

**Independent Test**: Calculate a known runway, request an explanation, and confirm the explanation uses only those calculated numbers and does not add new amounts.

**Acceptance Scenarios**:

1. **Given** a calculated runway, **When** the user asks for an explanation, **Then** the explanation uses only the calculated numbers.
2. **Given** an explanation, **When** the user reads it, **Then** it does not introduce income, bills, or dates that were not in the calculated results.
3. **Given** calculated results that contain an account number, **When** an explanation is requested, **Then** the account number is hidden before the explanation is requested.

---

### User Story 6 - Draft a hardship request (Priority: P2)

The user chooses a bill and drafts a hardship request. The draft includes the reason, what is being asked, and for how long. The user can ask to pause payments, lower the payment, or waive a fee. The draft uses only facts the user provided. The user edits the draft and sends it themselves.

**Why this priority**: A hardship request helps the user ask a lender for relief, and the user asked to edit and send it themselves.

**Independent Test**: Choose a saved bill, enter a reason, a request, and a length of time, and confirm the draft contains those facts and no invented amounts or dates. Confirm the helper does not send the letter.

**Acceptance Scenarios**:

1. **Given** a saved bill, **When** the user asks for a hardship draft with a reason, a request to pause, lower the payment, or waive a fee, and a length of time, **Then** the draft includes those details and the bill's lender.
2. **Given** a hardship draft, **When** the user reads it, **Then** it does not add facts the user did not provide.
3. **Given** a hardship draft, **When** the user edits it, **Then** the edited text is what the user can keep.
4. **Given** a hardship draft, **When** the user is done, **Then** the helper does not send the letter.
5. **Given** bill details that contain an account number, **When** a draft is requested, **Then** the account number is hidden before the draft is requested.

---

### Edge Cases

- What happens when income is zero? The runway uses savings, must-pay bills, and spendings counted in the runway, and shows the week money runs out.
- What happens when unemployment ends? Weeks after the end date do not include unemployment.
- What happens when severance is paid after some bills are due? Those earlier weeks do not include that severance payment.
- What happens when a week cannot cover the must-pay bills and counted spendings due that week? That week is shown as a short week.
- What happens when money runs out after at least one covered week? The run-out date is the last day of the last week the money still covered.
- What happens when the first calculated week falls short? There is no covered week, and the run-out date is the day before the runway starts.
- What happens when savings and income cover every week the user chose to calculate? The helper says money does not run out in those weeks.
- What happens when the user has not chosen how many weeks to calculate? The helper asks for that number before showing a runway.
- What happens when the user enters fewer than 1 week? The helper asks for a whole number of weeks of at least 1.
- What happens when a bill is marked can-wait? The bill stays saved and visible, and the runway leaves it out.
- What happens when the user adds more than one other-income item? Each amount is counted on its own arrival date.
- What happens when the user skips a spending question? Money keeps the answers already given and does not invent a spending amount.
- What happens when no spending is marked can-cut? Money says there are no cuts to suggest.
- What happens when a spending is left out of the runway? It stays saved, and the runway does not include it.
- What happens when a counted spending is confirmed as cut? The runway no longer includes that spending.
- What happens when the user wants suggestions from a document? The user can upload a new document in Money or choose an existing termination file.
- What happens when a document has no usable amounts? The helper says it found no amounts to suggest, and saved details stay unchanged.
- What happens when the user has not saved Money details yet? The helper asks for the details before showing a runway.
- Bank connections, sending letters, and investment advice are not part of this feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The navigation bar MUST include Money.
- **FR-002**: Choosing Money MUST show only the Money section.
- **FR-003**: The user MUST be able to enter and save current savings.
- **FR-034**: The user MUST be able to choose and save how many weeks the runway calculates. The number of weeks MUST be a whole number of at least 1.
- **FR-004**: The user MUST be able to enter and save severance as an after-tax amount with one or more pay dates.
- **FR-005**: The user MUST be able to enter and save unemployment with a weekly amount, a start date, and an end date.
- **FR-006**: The user MUST be able to enter and save one or more other-income items, each with an amount and the date it arrives.
- **FR-007**: The user MUST be able to enter and save bills with an amount, due date, how often the bill is due, a lender, and whether the bill must be paid or can wait.
- **FR-008**: The runway MUST be calculated week by week, for the number of weeks the user chose, from savings, income, must-pay bills, and spendings the user chose to count in the runway.
- **FR-009**: The runway calculation MUST use the entered numbers only.
- **FR-010**: The results MUST show weeks covered, the date money runs out, and any week that falls short. Weeks covered MUST be the number of weeks before the first short week, or the chosen week count when no week falls short. When money runs out after at least one covered week, the run-out date MUST be the last day of the last week the money still covered. When the first calculated week falls short, the run-out date MUST be the day before the runway starts.
- **FR-011**: The results MUST be shown both with unemployment and without unemployment.
- **FR-012**: Can-wait bills MUST be saved and shown, and MUST be left out of the runway.
- **FR-013**: The user MUST be able to change, pause, or remove a bill in a what-if and see the new runway without changing the saved bills.
- **FR-014**: Money MUST ask about subscriptions, memberships, dining out, shopping, transportation, and other spending.
- **FR-015**: The user MUST be able to save each spending with a name, amount, how often it is paid, whether it can be cut, and whether it counts in the runway.
- **FR-016**: Money MUST list spendings marked can-cut and show how much cutting them would save each month.
- **FR-035**: Monthly savings MUST convert each spending to a monthly amount: weekly times 52 divided by 12, every two weeks times 26 divided by 12, twice a month times 2, monthly as entered, and yearly divided by 12.
- **FR-017**: A spending cut MUST NOT change saved spending or the runway until the user confirms the cut.
- **FR-033**: A confirmed cut MUST remove that spending from the runway only when the user chose to count that spending in the runway.
- **FR-018**: Savings from cuts MUST be calculated from the entered spending amounts.
- **FR-019**: The helper MUST be able to suggest amounts from a document uploaded in Money or from an existing termination file.
- **FR-020**: Each suggested amount MUST show the source line from the document.
- **FR-021**: A suggested amount MUST NOT be saved until the user confirms it.
- **FR-022**: The helper MUST be able to explain the runway using only the calculated numbers.
- **FR-023**: The user MUST be able to draft a hardship request for a chosen bill, including the reason, whether the request is to pause payments, lower the payment, or waive a fee, and for how long.
- **FR-024**: A hardship draft MUST use only facts the user provided.
- **FR-025**: The user MUST be able to edit a hardship draft.
- **FR-026**: The helper MUST NOT send a hardship letter.
- **FR-027**: Account numbers MUST be hidden before any document, result, or bill detail is used for suggestions, an explanation, or a hardship draft.
- **FR-028**: Money MUST show `Estimate only, not financial advice.`
- **FR-029**: Money MUST NOT connect to a bank, send letters, or give investment advice.
- **FR-030**: Money MUST follow `docs/design/DESIGN.md` and remain usable at 375px and 1440px.
- **FR-031**: The runway calculation MUST be checked with known answers, including unemployment ending, late severance, and zero income.
- **FR-032**: Spending savings MUST be checked with a known cut amount.

### Key Entities

- **Savings**: The money the user has now.
- **Runway Length**: The number of weeks the user chooses to calculate.
- **Severance Payment**: An after-tax severance amount and the date it is paid.
- **Unemployment Benefit**: A weekly amount, a start date, and an end date.
- **Other Income**: An amount and the date it arrives. The user can save more than one.
- **Bill**: An amount, due date, how often it is due, lender, and whether it must be paid or can wait.
- **Spending**: A subscription or other spending with a name, amount, how often it is paid, whether it can be cut, and whether it counts in the runway.
- **Runway Result**: Weeks covered, the date money runs out, short weeks, and whether unemployment was included.
- **What-if Change**: A temporary bill change, pause, or removal that does not change saved bills.
- **Amount Suggestion**: A suggested amount and the source line it came from.
- **Hardship Draft**: A letter draft for one bill, with a reason, the request, and how long the request lasts.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can open Money and see only that section in one navigation choice.
- **SC-002**: For each known test case, including benefits ending, late severance, and zero income, the shown weeks covered, run-out date, and short weeks match the known answers for the number of weeks the user chose.
- **SC-003**: 100% of runway results are shown both with unemployment and without unemployment.
- **SC-004**: A can-wait bill changes the runway result by $0.
- **SC-005**: After a what-if change, pause, or removal, 100% of saved bills remain unchanged.
- **SC-006**: A user can answer the spending questions and see possible savings in under 5 minutes.
- **SC-007**: For a known can-cut spending, the shown monthly savings match the entered amount and how often it is paid.
- **SC-008**: 0 spending cuts are saved before the user confirms them.
- **SC-009**: 0 suggested amounts are saved before the user confirms them.
- **SC-010**: 100% of suggestions show the source line from the document.
- **SC-011**: An explanation of a known result uses only the calculated numbers in that result.
- **SC-012**: A hardship draft for a known bill includes the user's reason, request, and length of time, and includes no fact the user did not provide.
- **SC-013**: 0 hardship letters are sent by the helper.
- **SC-014**: Account numbers are hidden before suggestions, explanations, or hardship drafts are requested.
- **SC-015**: Money shows `Estimate only, not financial advice.` whenever results are shown.
- **SC-016**: A user can enter the Money details and see a runway in under 5 minutes.

## Assumptions

- A saved profile with a name is required before Money can be used, matching the other personal sections.
- Amounts are in US dollars.
- A week starts on Monday.
- The runway starts with the current week.
- A week starts on Monday and ends on Sunday.
- Weeks covered counts only the weeks before the first short week.
- The user chooses how many weeks to calculate. The helper does not pick that number.
- Bill frequency choices are weekly, every two weeks, twice a month, monthly, and yearly.
- Spending frequency uses the same choices as bills.
- Cut savings are shown as a monthly amount.
- Severance can have more than one pay date.
- Other income is a one-time amount on the date it arrives.
- Amount suggestions can use a document uploaded in Money or a termination file already stored in the helper.
- Spending questions can be skipped. Skipped questions do not create spending records.
- A confirmed cut marks that spending as cut. It does not cancel a subscription with the provider.
- The user chooses, for each spending, whether it counts in the runway.
- The user provides the hardship reason, request, and length of time.
- The user's name from Profile may be used in a hardship draft.
- Suggestions, explanations, and hardship drafts may be unavailable until that help is set up. The runway calculation and spending questions still work without it.
- Keys for that help stay out of code and git.
- Bank connections, sending letters, cancelling subscriptions with a provider, and investment advice are out of scope.
