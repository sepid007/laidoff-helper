# Data Model: Money Runway

Amounts are stored as whole cents and shown as US dollars. Dates are calendar dates. Money records belong to the one local user and require a saved profile with a name.

## Money Settings

| Field | Meaning |
| --- | --- |
| savings_cents | Current savings. May be 0. |
| week_count | Whole number of weeks to calculate. At least 1. Empty until the user chooses it. |
| updated_at | When the settings were last saved. |

## Severance Payment

| Field | Meaning |
| --- | --- |
| id | Unique payment id. |
| amount_cents | After-tax amount paid on that date. Greater than 0. |
| pay_date | Date the payment arrives. |

The user can save more than one severance payment.

## Unemployment Benefit

| Field | Meaning |
| --- | --- |
| weekly_amount_cents | Weekly unemployment amount. Greater than 0. |
| start_date | First date the benefit can count. |
| end_date | Last date the benefit can count. On or after the start date. |

Money stores one unemployment benefit. A missing benefit means both runway results are the same.

## Other Income

| Field | Meaning |
| --- | --- |
| id | Unique income id. |
| amount_cents | Amount that arrives once. Greater than 0. |
| arrives_on | Date the amount arrives. |

## Bill

| Field | Meaning |
| --- | --- |
| id | Unique bill id. |
| amount_cents | Amount due each time. Greater than 0. |
| due_date | Anchor due date. |
| frequency | Weekly, every two weeks, twice a month, monthly, or yearly. |
| lender | Who the bill is paid to. |
| priority | Must-pay or can-wait. |

Can-wait bills stay saved and visible. The runway uses must-pay bills only.

## Spending

| Field | Meaning |
| --- | --- |
| id | Unique spending id. |
| category | Subscriptions, memberships, dining out, shopping, transportation, or other. |
| name | Spending name. |
| amount_cents | Amount paid each time. Greater than 0. |
| frequency | Same choices as a bill. |
| paid_on | Date the spending is next paid. Used to place a counted spending in a week. |
| can_cut | Whether the user marked this spending as one that can be cut. |
| counts_in_runway | Whether the user chose to count this spending in the runway. |
| cut_confirmed | Whether the user confirmed the cut. Starts false. |

A skipped spending question creates no spending record.

## Money Document

| Field | Meaning |
| --- | --- |
| id | Unique document id. |
| original_name | Uploaded file name. |
| stored_name | Name under the local uploads folder. |
| content_type | Uploaded content type. |
| size_bytes | File size. At most 10 MB. |
| uploaded_at | When the document was uploaded. |

A Money upload uses the same file types as termination files. An existing termination file can be chosen without copying it into this table.

## Amount Suggestion

Suggestions are returned for review and are not saved.

| Field | Meaning |
| --- | --- |
| target | Matching Money field: savings, severance amount, unemployment weekly amount, other-income amount, bill amount, or spending amount. |
| amount_cents | Suggested amount. |
| source_line | Line from the extracted document text. |
| document_name | Name of the upload or termination file. |

## Runway Result

A runway result is calculated and is not saved as Money input.

| Field | Meaning |
| --- | --- |
| includes_unemployment | Whether this result counted unemployment. |
| week_count | Number of weeks calculated. |
| weeks_covered | Weeks before the first short week, or the chosen week count when no week falls short. |
| runs_out_on | Last day of the last covered week. The Sunday before the runway starts when the first week falls short. Empty when no chosen week falls short. |
| short_weeks | Each short week's Monday and Sunday. |
| message | `Money does not run out in these weeks.` when no chosen week falls short. |

Each runway response includes one result with unemployment and one result without unemployment.

## What-if Change

| Field | Meaning |
| --- | --- |
| bill_id | Saved bill to change for this calculation. |
| action | Change, pause, or remove. |
| amount_cents | Replacement amount, when the action is change. |
| due_date | Replacement due date, when the action is change. |
| frequency | Replacement frequency, when the action is change. |
| lender | Replacement lender, when the action is change. |
| priority | Replacement must-pay or can-wait choice, when the action is change. |

A what-if change is not written to the saved bill.

## Hardship Draft

| Field | Meaning |
| --- | --- |
| id | Unique draft id. |
| bill_id | Bill the request is about. |
| reason | Reason the user entered. |
| request_kind | Pause payments, lower the payment, or waive a fee. |
| duration | How long the request lasts, in the user's words. |
| body | Draft text. The user can edit it. |
| updated_at | When the draft was last saved. |

The helper does not send the draft.

## Monthly Savings

| Field | Meaning |
| --- | --- |
| spending_id | Can-cut spending. |
| monthly_cents | Weekly amount times 52 divided by 12, every-two-weeks amount times 26 divided by 12, twice-a-month amount times 2, monthly amount as entered, or yearly amount divided by 12. |
| cut_confirmed | Whether this amount is already a confirmed cut. |

## Validation

- Savings may be 0 and must not be negative.
- Week count must be a whole number of at least 1.
- Severance, unemployment, other income, bill, and spending amounts must be greater than 0.
- Unemployment end date must be on or after the start date.
- A bill needs an amount, due date, frequency, lender, and must-pay or can-wait choice.
- A spending needs a name, amount, frequency, payment date, can-cut choice, and counts-in-runway choice.
- A hardship draft needs a saved bill, a reason, a request kind, and a duration.
- A suggestion amount must be greater than 0, and its source line must appear in the extracted text.

## State Transitions

- A spending starts with `cut_confirmed` false. Confirming a cut sets `cut_confirmed` true. The saved spending stays.
- A counted spending stays in the runway until its cut is confirmed. An uncounted spending stays out of the runway before and after a confirmed cut.
- A suggestion stays unsaved until the user confirms it. Rejecting it leaves Money details unchanged.
- A what-if starts empty. Clearing it returns the runway to the saved bills.
- A hardship draft can be created and then edited. Editing changes the saved draft text only.
