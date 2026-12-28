# Contract: UI Changes

Changes are on the existing Jobs application draft panels. Reuse `Button`, `Field`, `Panel`, and `StatusMessage`. Every control works at 375px and 1440px and meets WCAG AA contrast. Profile, research, fit score, safety, saved copy, and follow-ups stay as they are.

## Cover letter and referral request (changed)

After Continue to drafting, each new cover letter and referral request shows the review result with the draft.

When the review finished and the drafter changed the text, show:

- Heading: "Before"
- The first draft
- Heading: "After"
- The revised draft
- Each change that was actually made, with its reason

Do not show an allowed edit the drafter did not use as if it were a change.

When a reviewer edit was rejected, show the unsupported fact and say that edit was not used.

When the reviewer found nothing to change, show "The reviewer found nothing to change." and the first draft. Do not show an empty Before and After.

When the reviewer failed, show the first draft and "This draft was not reviewed." Do not show Before, After, or reviewer reasons.

When the revision failed, show the first draft and "The revision did not finish."

When a copied stretch remains, show each stretch and say it is still copied from the posting.

When the last claim check failed, keep "This draft could not be written from the resume alone." Show **Edit** and **Discard**. Do not show **Approve** until the user has saved an edit.

When the draft is waiting, keep **Approve**, **Edit**, and **Discard**. A remaining copied stretch or a new-fact warning does not hide Approve.

## User edit (changed)

After the user saves an edit that adds an unsupported fact, show a warning that names each fact. Keep the edited text. The user can keep editing or approve.

If the edit adds only facts supported by the resume, the posting, or approved research, show no new-fact warning.

A draft written before this feature is shown as it is today, with no review headings.

## Unchanged screens

Resume comparison, research, practice questions, interview prep, the EDD record, exports, People, and Money are not given this review display.
