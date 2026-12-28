# Research: Jobs Fit, Safety, Saved Copies, and Follow-ups

All Technical Context items are resolved below. No new packages are needed. The existing stack already covers writing, search, storage, and tests.

## R1. Split Research and drafts into two runs

- **Decision**: Keep `POST /api/jobs/applications/{id}/agent/research` as the first run, still named Research and drafts. That run researches the company, scores fit, runs the location and work-authorization checks, and stops. It does not write a comparison, cover letter, or referral request. Add `POST /api/jobs/applications/{id}/agent/draft` for Continue to drafting. The draft run is allowed only after a research run for that application has ended, and only when no research or draft run is already going.
- **Rationale**: The spec requires the first run to stop, and drafting to start only after the click. A separate run keeps the existing research limits, log, cancel, and approval behavior, and gives drafting its own log.
- **Alternatives considered**: Keep one run and pause it until the click. Rejected because a paused background run would hold the 10-minute clock and the "already running" lock. Writing drafts in the same run after a delay was rejected because the spec says drafting must not start on its own.

## R2. Research graph and fallback stop before drafts

- **Decision**: In `jobs_graph.py`, change the research graph so `sections` goes to a new `fit` node, then to `approval_gate`. Remove the `drafts` edge from the research graph. The standard-steps fallback also stops after research topics. The draft run calls the existing `_referrals`, `_comparison`, and `_cover_letter` functions, and passes only approved research.
- **Rationale**: Today both the agent path and the fallback path draft inside Research and drafts. The fallback drafts first; the agent drafts after research. Both must stop after research and the fit score.
- **Alternatives considered**: Leave fallback drafting as it is. Rejected because FR-001 applies to the fallback run too.

## R3. Drafts use only approved research

- **Decision**: The draft run builds its research context from agent items whose state is `approved`. Waiting, discarded, and check-failed findings are left out. If none are approved, the drafts use the cleaned posting, the resume, and the Profile only.
- **Rationale**: Clarification on 2026-12-28: Continue to drafting does not wait for approval, and drafts use only research already approved.
- **Alternatives considered**: Pass waiting findings and label them unapproved. Rejected because the spec says a waiting finding must not be used as a fact.

## R4. Fit parts and the calculated total

- **Decision**: After research sections are saved, one writing-service call returns a score from 0 to 100, a reason, and resume evidence for each used part. Career goals are scored only when that Profile field is non-empty. Python checks that each evidence quote appears in the resume used for the run. A part whose evidence is missing is rejected and shown as not scored from the resume. Each part is saved as its own waiting item: `fit_skills`, `fit_experience`, and `fit_goals`. The writing service does not return the total. After the user approves every used part, Python calculates the total and rounds half up to a whole number. Full score: skills × 0.40 + experience × 0.35 + career goals × 0.25. Empty career goals: skills × 0.53 + experience × 0.47, labeled Partial score. If a used part is discarded or could not be scored, the total is Not available.
- **Rationale**: The spec requires the model to score each part with a reason and resume evidence, and requires a separate calculation of the total. Per-part items reuse the existing approve and discard route.
- **Alternatives considered**: One combined fit item. Rejected because the user approves or discards each part. Letting the model return the total was rejected by FR-007. Python's banker's rounding was rejected because "nearest whole number" should send .5 upward.

## R5. Location and work-authorization checks without guessing

- **Decision**: Python compares only text the user saved and phrases the posting states. It looks for explicit posting statements of location, remote, hybrid, on-site, and work authorization. If the Profile field is empty, or the posting states no matching fact, or the two texts cannot be compared without interpreting them, the result is Not checked. A conflict is reported only when both sides are present and clearly disagree, and the result quotes the posting text used. Preferred locations and remote preference are separate results. Work authorization is a third result. None of these results block Continue to drafting. No model call is used for the checks.
- **Rationale**: The spec says never guess, and an unclear comparison shows Not checked. A model comparison could infer a location or authorization the posting does not state.
- **Alternatives considered**: Ask the writing service whether the job conflicts. Rejected because that can guess. Treat silence as a match. Rejected by FR-012.

## R6. Posting safety before any model sees posting text

- **Decision**: Add `posting_safety.py`. Before Prepare, research, or interview prep sends posting text to the writing service, including pasted text and text read from a job link, it builds a cleaned copy: Unicode format and bidi controls removed, HTML comments removed, and markup hidden with `hidden`, `aria-hidden="true"`, `display:none`, or `visibility:hidden` removed. The saved or pasted original is not rewritten. Visible instruction-like lines are found with a fixed list of phrases, including "ignore previous instructions", "ignore your instructions", "disregard your instructions", and "system prompt". If any such line is found, the step returns those lines and does not send the posting until the same request is repeated with `safety_confirmed: true`. If the user does not continue, nothing from that step is written. If hidden text was removed but no instruction-like line is found, the step continues with the cleaned copy and shows no safety warning. Company research page reads stay as they are today.
- **Rationale**: FR-014 through FR-016 require removal, display, a wait, and an unchanged original. Prepare can read a link before the check, because reading the page is not sending the posting to the writing service.
- **Alternatives considered**: Rewrite the stored posting. Rejected by FR-015. Pause on every hidden character, even with no instruction-like line. Rejected because the spec waits only when instruction-like lines are found, and shows no warning when there are no hidden characters and no instruction-like lines. A warning for hidden-only text is unnecessary if the cleaned copy is what gets sent.

## R7. Read-only Applied copy

- **Decision**: On the first change to Applied, insert one row in a new `jobs_applied_copies` table: posting text, resume text used for that application, approved cover letter text, and the Applied date. If there is no approved cover letter, `letter_text` stays empty and the UI shows Not available. If no resume is attached, `resume_text` stays empty and the UI shows Not available. Later edits and a later Applied mark do not update the row. There is no update or delete route for the copy. Interview prep uses the copy when the row exists. When the saved resume is Not available, interview prep uses the current resume and says so. When no copy exists, interview prep uses the current posting and current resume.
- **Rationale**: The copy must be created by the user's Applied action, stay read-only, and survive later edits. Applications already Applied before this feature have no row, so the UI shows Not available.
- **Alternatives considered**: Copy files on disk. Rejected because resume and letter text already live in the database, and a text copy is enough for interview prep. Replace the copy on a second Applied mark. Rejected by FR-018.

## R8. Follow-ups after 10 Applied days

- **Decision**: Stop creating a follow-up when the status changes to Applied. When the Jobs application summary is read, and when a status changes, Python may create one new follow-up suggestion if all of these are true: current status is Applied; no follow-up is waiting; fewer than two follow-up suggestions have been created for the application, counting old `agent_suggestions` follow-ups and new ones; and the required quiet period has passed. For the first new suggestion, the quiet period is 10 days after the latest status change, with no later status change. For the second, the first suggestion must already be approved or dismissed, and 10 days must have passed from that decision date with the status still Applied and unchanged. The proposed date is today. Approval still adds the same Calendar reminder. A waiting 7-day suggestion from before this feature stays waiting and counts toward the two.
- **Rationale**: The old rule created the suggestion immediately, dated 7 days later. The new rule creates it only after the quiet period, so the check has to run when the user opens the application or changes status. There is no separate background clock in this local app.
- **Alternatives considered**: Create the suggestion at Applied time with a date 10 days later. Rejected because a status change during those 10 days must prevent that suggestion, and the second suggestion's start date is the first decision, not the Applied date. A daily timer was rejected because the app is a local page the user opens.

## R9. New follow-up rows without changing the old unique rule

- **Decision**: Keep existing `agent_suggestions` rows unchanged. Store new follow-up suggestions in a new `jobs_followup_suggestions` table. The summary returns both. Approving a new suggestion uses the same Calendar reminder behavior. The old table's `UNIQUE (status_change_id, kind)` stays, because a second follow-up is not tied to a new Applied status change, and the spec says stored changes only add.
- **Rationale**: Putting a second follow-up in the old table would require changing or rebuilding that unique rule.
- **Alternatives considered**: Rebuild `agent_suggestions` without the unique rule. Rejected because that renames or replaces an existing table. Attach the second follow-up to a later status change. Rejected because the second suggestion is caused by quiet days, not by a new status change.

## R10. Additive storage and Not available

- **Decision**: Add four nullable Profile columns: `career_goals`, `preferred_locations`, `remote_preference`, `work_authorization`. Add tables `jobs_fit_scores`, `jobs_fit_checks`, `jobs_applied_copies`, and `jobs_followup_suggestions`. Add the new fit item kinds. Do not rename or delete existing columns, tables, or rows. When an older application has no fit score or Applied copy, the summary returns `available: false` and the UI shows Not available.
- **Rationale**: Matches FR-024 and FR-025, and the existing pattern of `ALTER TABLE ... ADD COLUMN`.
- **Alternatives considered**: Store fit results only inside `agent_runs.result`. Rejected because the score, checks, and copy must still be readable after the run record is no longer the thing the page opens.

## R11. Scope left unchanged

- **Decision**: Do not change EDD record routes, exports, People, Money, company page research, search limits, or the rule that page text is data. Do not add a reviewer, job board search, Gmail sync, or automatic apply.
- **Rationale**: FR-004, FR-026, and FR-027.
- **Alternatives considered**: Also clean company research pages with the posting safety check. Rejected because the spec limits that check to posting text used by Prepare, research, and interview prep.
