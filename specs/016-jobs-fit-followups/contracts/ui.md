# Contract: UI Changes

Changes are on Profile and the existing Jobs screens. Reuse `Button`, `Field`, `Panel`, and `StatusMessage`. Every control works at 375px and 1440px and meets WCAG AA contrast.

## Profile (changed)

Add four optional fields under the current Profile fields:

- Career goals
- Preferred locations
- Remote preference
- Work authorization

Each may be left empty. Saving does not fill an empty field.

## Posting safety (new)

Before Prepare, Research and drafts, or interview prep sends posting text, if instruction-like lines were found, show:

- Heading: "Instruction-like lines in this posting"
- The lines, quoted
- **Continue** and **Stop**

Stop leaves the original text unchanged and writes nothing from that step. Continue repeats the same action with confirmation. If no instruction-like line was found, this panel is not shown.

## Research and drafts (changed)

The button label stays "Research and drafts". While it runs, the panel says it is researching and scoring fit. When it ends, the panel shows research sections, the fit score, and the fit checks. It does not show a new comparison, cover letter, or referral request from that run.

**Continue to drafting** appears only after that run has ended. It stays available when a warning is shown, a check says Not checked, or research or fit parts are still waiting.

## Fit score (new)

Show each used part with its score, reason, and resume evidence, plus Approve and Discard. While a used part is waiting, show "The total is waiting for approval." When the total is final, show the whole number and either "Fit score" or "Partial score". If a part was discarded or could not be scored, show "Total not available." If no score exists, show "Not available."

If Profile career goals changed after the score was made, show that the score used the earlier Profile.

## Fit checks (new)

Show three results: location, remote preference, and work authorization. Each is a conflict warning, no conflict, or "Not checked". A conflict quotes the posting text used. None of these results hide Continue to drafting.

## Applied copy (new)

On the application, show the saved posting, resume, and letter as read-only, with the Applied date. There is no edit control. If no copy exists, show "Not available." If the saved letter or resume is missing, show "Not available" for that part.

When interview prep used the copy, show "Used the copy saved when this job was marked Applied."

## Follow-ups (changed)

Do not show a new suggestion 7 days after Applied. When a 10-day suggestion is due, show it with the existing approve and dismiss actions. A suggestion already approved stays as it is. At most two suggestions appear for one application.

## Unchanged screens

EDD record, exports, People, and Money keep their current screens and results.
