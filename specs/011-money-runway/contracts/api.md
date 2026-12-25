# API Contract: Money Runway

Base URL during local development: `http://127.0.0.1:8000`

Existing profile, file, checklist, journal, and calendar endpoints stay unchanged. Every Money endpoint requires a saved profile with a name. Amounts in requests and responses are US dollars with cents. Dates are `YYYY-MM-DD`.

The runway calculation uses saved Money details and request-only what-if changes. It does not call the model.

## `GET /api/money`

Returns saved settings, severance payments, unemployment, other income, bills, spendings, Money documents, and hardship drafts.

## `PUT /api/money`

Saves current savings and the number of weeks to calculate.

- `200` with the saved settings
- `400` when savings are negative or the week count is not a whole number of at least 1

## Severance, unemployment, other income, bills, and spendings

- `POST /api/money/severance` saves one after-tax payment and pay date.
- `PUT /api/money/severance/{id}` updates that payment.
- `DELETE /api/money/severance/{id}` removes that payment.
- `PUT /api/money/unemployment` saves the weekly amount, start date, and end date.
- `DELETE /api/money/unemployment` removes the saved benefit.
- `POST /api/money/income` saves one other-income amount and arrival date.
- `PUT /api/money/income/{id}` updates that income.
- `DELETE /api/money/income/{id}` removes that income.
- `POST /api/money/bills` saves a bill.
- `PUT /api/money/bills/{id}` updates a saved bill.
- `DELETE /api/money/bills/{id}` removes a saved bill.
- `POST /api/money/spendings` saves a spending.
- `PUT /api/money/spendings/{id}` updates a saved spending.
- `DELETE /api/money/spendings/{id}` removes a saved spending.

Each of these returns `400` when a required field is missing or invalid, and `404` when the id is not saved.

## `POST /api/money/spendings/{id}/cut`

Confirms a cut for one spending marked can-cut.

- `200` with the spending saved as cut
- `400` when the spending is not marked can-cut
- `404` when the spending is not saved

Confirming a cut does not change any other saved spending. The runway leaves that spending out only when it was counted in the runway.

## `GET /api/money/savings`

Returns can-cut spendings, each monthly savings amount, and the confirmed monthly savings total. When no spending is marked can-cut, the list is empty and the response says there are no cuts to suggest.

## `POST /api/money/runway`

Calculates the runway from saved Money details.

Optional body: a list of what-if changes. Each change names a saved bill and a change, pause, or removal. A change may replace amount, due date, frequency, lender, or priority for this calculation only.

The response includes:

- the result with unemployment
- the result without unemployment
- `Estimate only, not financial advice.`

Each result includes weeks covered, the run-out date or the message that money does not run out in these weeks, and any short weeks.

- `200` when savings and week count are saved
- `400` when savings or week count are not saved yet, or a what-if bill is not saved

A what-if request does not change saved bills.

## `POST /api/money/documents`

Uploads one Money document. Uses the same file types and 10 MB limit as termination files.

## `GET /api/money/documents`

Returns Money uploads. Existing termination files remain available from `GET /api/files`.

## `POST /api/money/suggestions`

Asks for amount suggestions from one Money document or one existing termination file.

The helper reads the text locally, hides account numbers, and then asks for suggestions. Each suggestion includes the target field, amount, source line, and document name. Nothing is saved.

- `200` with suggestions, or with a message that no amounts were found
- `400` when the document id is missing or the file cannot be used
- `503` when writing help is not set up

## `POST /api/money/suggestions/confirm`

Saves one confirmed suggestion to the matching Money field. A new bill or spending is saved only when its other required fields are included.

- `200` with the saved Money field
- `400` when the amount or required fields are missing

## `POST /api/money/explain`

Explains the latest calculated results using only those calculated numbers. Account numbers are hidden before the request. An explanation that adds an amount or date is not returned.

- `200` with the explanation
- `400` when no runway has been calculated
- `503` when writing help is not set up

## `POST /api/money/hardship`

Creates a hardship draft for one saved bill from the user's reason, request kind, and duration. Account numbers are hidden before the request. The draft is not sent.

- `200` with the draft
- `400` when the bill, reason, request kind, or duration is missing, or the draft adds a fact the user did not provide
- `503` when writing help is not set up

## `PUT /api/money/hardship/{id}`

Saves the user's edited draft text. The helper still does not send the letter.

## Out of scope

No endpoint connects to a bank, sends a hardship letter, cancels a subscription, or gives investment advice.
