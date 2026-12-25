# Quickstart: Money Runway

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name
- For suggestions, explanations, and hardship drafts, `OPENAI_API_KEY` in the local `.env` file. Leave the value out of git. The runway and spending questions work without that key.

Install backend dependencies after `pypdf` and `python-docx` are added to `backend/requirements.txt`.

## Run

Start the existing backend and frontend, then choose Money.

## Validate

1. Choose Money. Confirm only the Money section is shown.
2. Save a week count, savings, one must-pay bill, and one can-wait bill. Confirm the can-wait bill stays visible. Confirm the runway matches the same details with the can-wait bill removed.
3. Use a known zero-income case: savings that cover the first weeks, then a must-pay bill that makes a later week short. Confirm weeks covered, the Sunday run-out date, and the short week. See [data-model.md](./data-model.md) for the result fields and [research.md](./research.md) for the week rules.
4. Save unemployment that ends during the chosen weeks. Confirm the result with unemployment lasts longer than the result without it, and confirm weeks after the end date do not add unemployment.
5. Save a severance payment after the first bills are due. Confirm the earlier weeks do not include that payment.
6. Pause one must-pay bill in a what-if. Confirm the runway changes. Clear the what-if and confirm the saved bill is unchanged.
7. Answer a spending question, mark the spending can-cut, and count it in the runway. Confirm the monthly savings match the entered amount and frequency. Confirm the runway stays the same until the cut is confirmed, then confirm the cut and check that the runway no longer includes that spending.
8. Confirm a cut on a spending that was left out of the runway. Confirm the runway result stays the same.
9. Upload a text document with a known amount, and choose a termination file with a known amount. Confirm each suggestion shows the source line. Reject one and confirm saved details did not change. Confirm the other and check that the amount is saved.
10. Ask for an explanation of a known result. Confirm it uses only the calculated numbers.
11. Draft a hardship request for a saved bill. Confirm the draft includes the reason, request, length of time, and lender, and confirm the page does not send it.
12. Confirm Money shows `Estimate only, not financial advice.` with the results.
13. Confirm Money stays usable at 375px and 1440px.

## Automated tests

Run the backend tests with pytest. Include known answers for zero income, unemployment ending, and late severance. Include a can-wait bill that does not change the runway, a what-if that leaves saved bills unchanged, a known monthly cut amount, suggestion confirmation, account-number hiding, and a hardship draft that is not sent.

Run the frontend tests with Vitest. Include exclusive Money navigation, the disclaimer, saved Money details, what-if display, spending questions, and suggestion review.

Use a fake model in tests. Do not call the real model from the test command.
