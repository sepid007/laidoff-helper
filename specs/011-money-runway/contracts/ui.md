# UI Contract: Money Runway

## Navigation

- The navigation bar includes Money.
- Choosing Money shows only the Money section.
- Money uses the existing navigation style, including the current-page state and the narrow-screen menu.
- A user without a saved profile name sees the existing request to save a profile first.

## Disclaimer

- Whenever runway results are shown, the page shows `Estimate only, not financial advice.`

## Runway details

- Money asks for current savings and how many weeks to calculate.
- The user can save severance payments, each with an after-tax amount and pay date.
- The user can save unemployment with a weekly amount, start date, and end date.
- The user can save more than one other-income item, each with an amount and arrival date.
- The user can save bills with amount, due date, how often, lender, and must-pay or can-wait.
- Saved values are shown again later.
- Can-wait bills stay visible and are labeled as left out of the runway.
- If savings or the week count is missing, Money asks for those details and does not show a runway.
- If the week count is less than 1, Money asks for a whole number of weeks of at least 1.

## Results

- Results show weeks covered, the date money runs out, and any short week.
- One result includes unemployment. One result leaves unemployment out.
- When no chosen week falls short, Money says the money does not run out in those weeks.
- The same saved details show the same results each time.

## What-if

- The user can change, pause, or remove a bill in a what-if.
- The what-if runway updates.
- The saved bill stays unchanged.
- Clearing the what-if returns the runway to the saved bills.

## Spending

- Money asks about subscriptions, memberships, dining out, shopping, transportation, and other spending.
- A spending answer saves name, amount, how often, when it is paid, whether it can be cut, and whether it counts in the runway.
- A skipped question saves no spending.
- Can-cut spendings are listed with the monthly amount cutting them would save.
- When no spending is marked can-cut, Money says there are no cuts to suggest.
- A cut is saved only after the user confirms it.
- Confirming a cut does not say the subscription was cancelled with the provider.

## Suggestions

- The user can upload a new document in Money or choose an existing termination file.
- Each suggestion shows the amount and the source line.
- An unconfirmed or rejected suggestion does not change saved Money details.
- Confirming a suggestion saves that amount to the matching Money field.
- When a document has no usable amounts, Money says it found no amounts to suggest.

## Explanation and hardship draft

- The user can ask for an explanation of the calculated runway.
- The user can choose a saved bill and enter a reason, a request to pause payments, lower the payment, or waive a fee, and how long the request lasts.
- The draft is shown for editing.
- The page has no control that sends the letter.
- When writing help is not set up, Money says so and still shows the runway and spending questions.

## Layout

- Money follows `docs/design/DESIGN.md`.
- Forms and results reuse the shared panel, field, button, and status components.
- Text and controls meet WCAG AA contrast.
- Money remains usable at 375px and 1440px.
