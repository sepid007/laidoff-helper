# Feature Specification: Jobs Fit, Safety, Saved Copies, and Follow-ups

**Feature Branch**: `016-jobs-fit-followups`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Jobs: fit score, safety check, saved copies, follow-ups. Flow: Split Research and drafts into two runs: (1) research and fit score, then stop; (2) drafting, only after I click Continue to drafting. Fit score: Skills 40%, experience 35%, career goals 25%. The model scores each part with a reason and evidence from my resume. The total is calculated separately. If career goals are empty, use 53% and 47% for the other two and label it Partial score. Add optional Profile fields: career goals, preferred locations, remote preference, work authorization. Warn if the job conflicts with location or work authorization. If a field is empty, show Not checked. Never guess. I can still continue. Posting safety: Before Prepare, research, or interview prep sends any posting text to a model, including pasted text, remove hidden text and show me any instruction-like lines. Keep the original text. Saved copy: When first marked Applied, save a read-only copy of the posting, resume and letter. Interview prep uses it, or current files if none exists. Follow-ups: Replace the 7-day suggestion. Suggest one after 10 days with no activity, at most two per application. Never create duplicates, even if Applied is set again. Keep follow-ups already approved. Compatibility: Existing applications keep working, with Not available for new data. Database changes only add; nothing is renamed or deleted. Company web research stays. Do not change the EDD record, exports, People or Money. Not included: reviewer agent, job board search, Gmail sync, auto-apply."

## Clarifications

### Session 2026-12-28

- Q: What should count as activity that restarts the 10 quiet days before a follow-up is suggested? → A: Activity is only a status change on that application. Edits to notes, person contacted, or next step do not restart the 10 days.
- Q: After a job has been marked Applied, should a follow-up still be suggested if the status later changes to something other than Applied? → A: Suggest a follow-up only while the current status is still Applied. A later status stops new suggestions.
- Q: After the first follow-up suggestion is approved or dismissed, when should the second follow-up be suggested? → A: Suggest the second follow-up only after the first is approved or dismissed, and only if the status then stays Applied with no status change for another 10 days.
- Q: After the research-and-fit run finishes, must you approve or discard the research sections and fit parts before Continue to drafting is offered? → A: Offer Continue to drafting when the first run ends, even if research sections or fit parts are still waiting. Drafts use only research already approved.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Research first, then choose to draft (Priority: P1)

The user starts Research and drafts on a saved application. The first run researches the company and scores how well the job fits the user, then stops. It does not write a resume comparison, cover letter, or referral requests. Those drafts start only when the user clicks Continue to drafting, after the first run has ended. Research sections and fit parts may still be waiting for approval. Drafts use only research the user has already approved.

Company web research stays: company facts, interview reports, a recruiter, and people the user already knows there are still found and still wait for approval. The research agent, its limits, its log, and the fallback to the standard steps all stay in force for the research run.

**Why this priority**: This is the new order of the Jobs helper. The fit score and the later drafts both depend on research finishing first and waiting for the user.

**Independent Test**: Start Research and drafts on a test application. Confirm the run ends with research sections and a fit score, and with no new comparison, cover letter, or referral request. Leave the research sections and fit parts waiting, click Continue to drafting, and confirm those drafts are made and wait for approval. Confirm the drafts use only research already approved, and do not treat a waiting finding as a fact.

**Acceptance Scenarios**:

1. **Given** a saved application and a readable resume, **When** the user starts Research and drafts, **Then** the run researches the company and produces a fit score, then stops without writing a resume comparison, cover letter, or referral request.
2. **Given** the research-and-fit run has finished, **When** the user has not clicked Continue to drafting, **Then** no drafting run starts on its own.
3. **Given** the research-and-fit run has finished and the fit score and any warnings are shown, **When** the user clicks Continue to drafting, **Then** the resume comparison, cover letter, and referral requests are written, checked, and left waiting for approval, as drafts work today.
4. **Given** a location or work-authorization warning, a research section still waiting, or a fit part the user has not approved, **When** the user clicks Continue to drafting, **Then** drafting still starts. The warning, the waiting research, and the score do not block it.
5. **Given** some research is still waiting and some research is already approved, **When** drafting runs, **Then** the drafts use only the approved research. A waiting finding is not used as a fact. If no research is approved yet, the drafts use the posting, the resume, and the Profile, and they do not use the waiting findings.
6. **Given** the research-and-fit run has not finished, **When** the user looks at the application, **Then** Continue to drafting is not offered.
7. **Given** the research agent cannot be used, **When** Research and drafts runs, **Then** the app says it is using the standard research steps, still stops after research and the fit score, and still waits for Continue to drafting before any draft.
8. **Given** company research, **When** either run happens, **Then** findings still need a source and supporting text, page text is treated as data, nothing is saved to the application until the user approves it, and nothing is applied for or sent.

---

### User Story 2 - See a fit score with reasons (Priority: P1)

After the first run, the user sees a fit score for that application. The writing service scores three parts: skills, experience, and career goals. Each part has a score, a reason, and evidence quoted from the resume. The user approves or discards each part. The total is calculated from the part scores after the user approves them; the writing service does not supply the total.

When career goals are filled in on Profile, skills count 40%, experience 35%, and career goals 25%. When career goals are empty, career goals are left out, skills count 53%, experience 47%, and the result is labeled Partial score.

The user can add optional Profile fields: career goals, preferred locations, remote preference, and work authorization. Empty fields stay empty and are never filled by a guess.

**Why this priority**: The split run exists so the user can judge fit before any draft is written. The score is the decision point of the first run.

**Independent Test**: Fill in career goals, run research and fit on a posting that names skills and experience also present on the test resume, and confirm three part scores with reasons and resume evidence, a total that matches 40/35/25 after approval, and no total before approval. Clear career goals, run again, and confirm the label Partial score and a total that matches 53/47.

**Acceptance Scenarios**:

1. **Given** career goals are filled in, **When** the research-and-fit run finishes, **Then** the user sees separate scores for skills, experience, and career goals, each with a reason and evidence taken from the resume.
2. **Given** a part score is waiting, **When** the user has not approved it, **Then** the total is not shown as final. The page says the total is waiting for approval.
3. **Given** the user approves the part scores, **When** the total is shown, **Then** it equals skills × 0.40 + experience × 0.35 + career goals × 0.25, rounded to a whole number from 0 to 100, and the label is Fit score.
4. **Given** career goals are empty, **When** the research-and-fit run finishes, **Then** career goals are not scored, the other two parts are still scored with reasons and resume evidence, and the result is labeled Partial score.
5. **Given** a Partial score whose two parts are approved, **When** the total is shown, **Then** it equals skills × 0.53 + experience × 0.47, rounded to a whole number from 0 to 100.
6. **Given** the resume does not contain the evidence a part needs, **When** that part is scored, **Then** the part is not given a guessed score. It shows that it could not be scored from the resume, and the total waits until the user approves or discards that result.
7. **Given** the user discards a part score, **When** they look at the application, **Then** that part is not used in the total, and Continue to drafting remains available.
8. **Given** Profile, **When** the user saves career goals, preferred locations, remote preference, or work authorization, **Then** those values are kept with the other Profile fields and can be left empty.
9. **Given** a part score cites resume text, **When** that text is not in the resume used for the run, **Then** the part is rejected and the user is told the evidence was not found.

---

### User Story 3 - Warnings for location and work authorization (Priority: P1)

Before the user continues to drafting, the application shows whether the job conflicts with the user's preferred locations, remote preference, or work authorization. The check uses only what the user saved and what the posting states. If a needed Profile field is empty, that check shows Not checked. The app never guesses a location, a remote arrangement, or an authorization status. A warning, or Not checked, does not stop the user from continuing.

**Why this priority**: A high fit score is misleading if the job cannot be taken because of location or work authorization. The check has to be honest about what it did not check.

**Independent Test**: Set a preferred location and a work authorization, prepare a posting that states a different location and a different authorization requirement, run research and fit, and confirm a warning for each conflict. Clear those Profile fields, run again, and confirm each check shows Not checked and that Continue to drafting is still offered.

**Acceptance Scenarios**:

1. **Given** preferred locations or remote preference are filled in and the posting states a location or work arrangement, **When** the research-and-fit run finishes, **Then** the user sees whether those statements conflict.
2. **Given** work authorization is filled in and the posting states an authorization requirement, **When** the run finishes, **Then** the user sees whether that requirement conflicts with the saved authorization.
3. **Given** preferred locations, remote preference, or work authorization is empty, **When** the run finishes, **Then** the related check shows Not checked, and no location or authorization is inferred.
4. **Given** the posting does not state a location, work arrangement, or authorization requirement, **When** the related Profile field is filled in, **Then** that check shows Not checked rather than a match or a conflict.
5. **Given** a conflict warning or Not checked, **When** the user clicks Continue to drafting, **Then** drafting proceeds.
6. **Given** the posting states a location, work arrangement, or authorization requirement, **When** the check runs, **Then** the warning or result quotes the posting text it used, and does not add a requirement the posting does not state.

---

### User Story 4 - Posting text is checked before a model sees it (Priority: P1)

Before Prepare, research, or interview prep sends any job posting text to the writing service, including text the user pasted, the app removes hidden text from the copy that is sent and shows the user any instruction-like lines. The original posting text stays as it was saved or pasted. The user can read the flagged lines and decide whether to continue.

**Why this priority**: Prepare, research, and interview prep all read the posting. Hidden text and instruction-like lines can steer those steps if they are sent unread.

**Independent Test**: Paste a posting that contains a hidden line and a visible line that tells the reader to ignore instructions. Start Prepare, and confirm the original pasted text is still shown unchanged, the hidden line is absent from the text used for Prepare, and the instruction-like line is shown to the user before Prepare fills any field. Repeat for research and for interview prep.

**Acceptance Scenarios**:

1. **Given** pasted posting text, **When** the user starts Prepare, **Then** hidden text is removed from the copy sent for Prepare, instruction-like lines are shown, and the pasted text kept on the application is unchanged.
2. **Given** a saved posting, including one read from a job link, **When** the user starts research or interview prep, **Then** the same check happens before that posting text is sent, and the saved original is unchanged.
3. **Given** instruction-like lines were found, **When** the user is shown them, **Then** Prepare, research, or interview prep does not send the posting until the user chooses to continue.
4. **Given** the user chooses not to continue after seeing the lines, **When** they leave, **Then** nothing from that step is written, and the original text is unchanged.
5. **Given** the posting has no hidden text and no instruction-like lines, **When** Prepare, research, or interview prep starts, **Then** the user is not shown a safety warning, and the step continues as it does today.
6. **Given** page text from company research, **When** a page is read, **Then** that research page handling stays as it is today. This check applies to job posting text used by Prepare, research, and interview prep.

---

### User Story 5 - Keep a read-only copy when the job is first marked Applied (Priority: P2)

The first time an application is marked Applied, the app saves a read-only copy of the posting, the resume used for that application, and the cover letter. Later edits to the live posting, resume, or letter do not change that copy. Interview prep uses the saved copy when one exists. If none exists, interview prep uses the current posting and resume, as it does today.

**Why this priority**: Interview prep should match what was sent, not a posting or resume that changed afterward. It matters after applying, so it follows the research and score.

**Independent Test**: Approve a cover letter, mark a test application Applied, then edit the live posting and the resume. Start interview prep and confirm the practice questions cite the saved posting and saved resume, and that the saved copy cannot be edited. On an application that was never marked Applied, confirm interview prep still uses the current posting and resume.

**Acceptance Scenarios**:

1. **Given** an application that has never been Applied, **When** the user marks it Applied for the first time, **Then** a read-only copy is saved of the posting, the resume attached to that application, and the cover letter.
2. **Given** a saved copy exists, **When** the user later edits the posting, the resume, or the letter, **Then** the saved copy stays as it was on the first Applied date.
3. **Given** a saved copy exists, **When** interview prep starts, **Then** it uses the saved posting, saved resume, and saved letter, and it says that it used the copy saved when the job was marked Applied.
4. **Given** no saved copy exists, **When** interview prep starts, **Then** it uses the current posting and the current resume.
5. **Given** the application was already Applied before this feature, **When** the user opens it, **Then** the saved copy shows Not available, and interview prep uses the current files.
6. **Given** no cover letter exists when the job is first marked Applied, **When** the copy is saved, **Then** the posting and resume are saved, the letter is recorded as Not available, and interview prep still uses the saved posting and resume.
7. **Given** the user marks the same application Applied again later, **When** that change is saved, **Then** the first saved copy is kept and is not replaced.

---

### User Story 6 - Follow-up suggestion after 10 quiet days (Priority: P2)

When an application is still Applied and has had no status change for 10 days, the app suggests one follow-up, waiting for approval. It no longer suggests a follow-up 7 days after the Applied date. If the status is no longer Applied, no new follow-up is suggested. The second follow-up is suggested only after the first is approved or dismissed, and only if the status then stays Applied with no status change for another 10 days. An application gets at most two suggested follow-ups. Setting Applied again does not create a duplicate. Follow-ups the user already approved stay as they are.

A suggestion still waits for the user's approval, and approving it still adds the usual Calendar reminder. Nothing is sent.

**Why this priority**: Follow-ups matter after applying. Replacing the 7-day rule avoids a reminder that ignores a later status change, and the limit stops repeat suggestions.

**Independent Test**: Mark a test application Applied and make no status change for 10 days. Confirm one follow-up suggestion appears and none appeared at 7 days. On a second application, change the status away from Applied on day 5 and confirm no suggestion on day 10. On the first application, leave the first suggestion waiting and confirm no second suggestion appears. Approve the first suggestion, stay Applied with no status change for 10 days from that approval, and confirm a second suggestion. On a third application, dismiss the first suggestion and confirm the second appears only after 10 Applied days with no status change from the dismiss date. Resolve the second suggestion, stay Applied, and confirm a third is not created. Mark Applied again and confirm no extra suggestion.

**Acceptance Scenarios**:

1. **Given** an application is marked Applied, **When** 7 days pass with no status change, **Then** no follow-up is suggested.
2. **Given** an application is still Applied and has had no status change for 10 days, **When** that day is reached, **Then** one follow-up suggestion appears, waiting for approval, and nothing is sent.
3. **Given** the application's status changes away from Applied before 10 quiet days have passed, **When** day 10 from the Applied date is reached, **Then** no follow-up is suggested.
4. **Given** the status changes and later returns to Applied, **When** the count is checked, **Then** the 10 days start again from the latest status change, and a new suggestion is made only if the status is still Applied after those 10 days and the two-suggestion limit has not been reached.
5. **Given** the user saves a change to the application's notes, person contacted, or next step, and makes no status change, **When** 10 days pass from the last status change and the status is still Applied, **Then** the follow-up suggestion is still made. Those edits do not restart the 10 days.
6. **Given** a follow-up suggestion is already waiting for this application, **When** more days pass, **Then** no second suggestion is created while the first is still waiting.
7. **Given** the first follow-up suggestion was approved or dismissed, and the status then stays Applied with no status change for 10 days from that approval or dismissal, **When** that day is reached, **Then** one second follow-up suggestion appears, waiting for approval.
8. **Given** the first follow-up suggestion was approved or dismissed less than 10 days ago, **When** the status is still Applied and has not changed, **Then** the second suggestion is not created yet.
9. **Given** two follow-up suggestions have already been created for this application, including any the user dismissed, **When** more quiet days pass, **Then** no third suggestion is created.
10. **Given** the user changes the application away from Applied and later marks it Applied again, **When** that change is saved, **Then** no duplicate follow-up is created from that status change alone.
11. **Given** a follow-up the user already approved, **When** this feature is in use, **Then** that follow-up and its Calendar reminder stay unchanged.
12. **Given** the user approves a new follow-up suggestion, **When** they confirm it, **Then** the follow-up and its Calendar reminder are added the same way an approved follow-up is added today.

---

### User Story 7 - Existing applications keep working (Priority: P3)

Applications saved before this feature still open, still show their current research, drafts, and follow-ups, and can still be prepared, researched, and updated. New information that does not exist for them shows Not available. Company web research stays. The EDD record, exports, People, and Money are unchanged.

**Why this priority**: The user already has applications in progress. New fields must not hide or rewrite that work.

**Independent Test**: Open an application created before this feature, confirm its status, posting, research, drafts, and follow-ups are still there, and confirm the fit score and saved copy show Not available. Confirm exports, the EDD record, People, and Money are unchanged after opening and researching that application.

**Acceptance Scenarios**:

1. **Given** an application saved before this feature, **When** the user opens it, **Then** its existing posting, status, research, drafts, and follow-ups are still shown and usable.
2. **Given** that older application has no fit score or saved copy, **When** the user looks for those, **Then** each shows Not available until a new research-and-fit run or a first Applied copy creates them.
3. **Given** an older application, **When** the user starts Research and drafts, **Then** it uses the new two-run flow, and previous approved research stays unless the user replaces it by approving a new section.
4. **Given** this feature is in use, **When** the user opens exports, the EDD record, People, or Money, **Then** those areas behave as they did before this feature.
5. **Given** stored application data from before this feature, **When** the app is updated, **Then** existing records are still readable. New information is added; existing names and records are not removed.

### Edge Cases

- What happens when the research-and-fit run stops because of the search, time, or action limit? The findings and any fit parts already produced stay, unfinished research topics are marked incomplete as they are today, and Continue to drafting is offered only after the run has ended.
- What happens when the writing service cannot score a part? That part shows that it could not be scored, no total is invented, and the user can still continue to drafting.
- What happens when the user changes career goals after a score exists? The saved score stays until the next research-and-fit run. The application notes that the score used the earlier Profile.
- What happens when preferred locations conflict and remote preference matches, or the reverse? Each filled check is shown on its own. A match on one does not hide a conflict or a Not checked on the other.
- What happens when the posting uses hidden characters inside otherwise visible sentences? Those hidden characters are removed from the copy sent to the writing service. The visible sentence, if it is instruction-like, is still shown to the user. The original text is kept.
- What happens when interview prep starts and a saved copy exists but the saved letter is Not available? Practice questions use the saved posting and saved resume, and the letter is not taken from a later draft unless the user asks to use current files.
- What happens when the resume used at Applied time was later replaced? The saved copy keeps the resume text from the first Applied moment. Interview prep uses that saved text.
- What happens when a waiting 7-day follow-up suggestion already exists from before this feature? It stays waiting. It counts as one suggestion for that application. No additional suggestion is created while it is waiting, and none is created only because Applied is set again.
- What happens when the application leaves Applied and later returns? While the status is not Applied, no new follow-up is suggested. Each status change restarts the 10 days. A new Applied status does not by itself create a follow-up.
- What happens when a follow-up is already waiting and the status then leaves Applied? The waiting suggestion stays until the user approves or dismisses it. No new suggestion is created while the status is not Applied.
- What happens when the user dismisses a follow-up suggestion? That suggestion counts toward the two. It is not recreated for the same quiet period. If it was the first suggestion, the second may be suggested only after the status stays Applied with no status change for 10 days from the dismissal.
- What happens when the first suggestion is approved or dismissed and the status then leaves Applied? No second suggestion is created while the status is not Applied.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The app MUST split Research and drafts into two runs. The first run MUST research the company and produce the fit score, then stop. It MUST NOT write the resume comparison, cover letter, or referral requests.
- **FR-002**: The second run MUST start only after the user clicks Continue to drafting. The app MUST NOT start drafting on its own when the first run ends.
- **FR-003**: Continue to drafting MUST be offered as soon as the research-and-fit run has ended. The user MUST be able to continue when a warning is shown, when a check says Not checked, when a research section or fit part is still waiting, or when a fit part was discarded or could not be scored. Approving or discarding those items MUST NOT be required first.
- **FR-003a**: Drafts MUST use only research the user has already approved. A waiting research finding MUST NOT be used as a fact. If no research is approved yet, the drafts MUST use the posting, the resume, and the Profile, and MUST NOT use the waiting findings.
- **FR-004**: Company web research MUST stay: company facts, interview reports, a recruiter, and people the user already knows. Research findings, source checks, approval, the research log, research limits, and fallback to the standard research steps MUST stay in force for the first run.
- **FR-005**: When career goals are filled in, the fit score MUST use skills at 40%, experience at 35%, and career goals at 25%.
- **FR-006**: The writing service MUST score each used part and MUST give a reason and evidence from the resume for that part. A part whose evidence is not in the resume used for the run MUST be rejected.
- **FR-007**: The total MUST be calculated from the approved part scores and the weights in FR-005 or FR-008. The writing service MUST NOT supply the total. Each part score and the total MUST be a whole number from 0 to 100. The total MUST be rounded to the nearest whole number.
- **FR-008**: When career goals are empty, the app MUST NOT score career goals. It MUST weight skills at 53% and experience at 47%, and MUST label the result Partial score.
- **FR-009**: The total MUST NOT be shown as final until the user approves the part scores used in it.
- **FR-010**: Users MUST be able to add optional Profile fields for career goals, preferred locations, remote preference, and work authorization. The app MUST allow each of these fields to stay empty and MUST NOT guess a value for an empty field.
- **FR-011**: After the research-and-fit run, the app MUST warn when the posting conflicts with a filled preferred location, remote preference, or work authorization. The check MUST use only the saved Profile value and text stated in the posting.
- **FR-012**: If the Profile field needed for a check is empty, or the posting does not state the matching fact, that check MUST show Not checked. The app MUST NOT treat a missing fact as a match or as a conflict.
- **FR-013**: A location or work-authorization warning, and a Not checked result, MUST NOT block Continue to drafting.
- **FR-014**: Before Prepare, research, or interview prep sends any job posting text to the writing service, including pasted text, the app MUST remove hidden text from the copy that is sent and MUST show the user any instruction-like lines in that posting.
- **FR-015**: The original posting text MUST be kept unchanged. The safety check MUST NOT rewrite the saved or pasted posting.
- **FR-016**: When instruction-like lines are found, the app MUST wait for the user to continue or stop before sending that posting text. If the user stops, that step MUST write nothing.
- **FR-017**: The first time an application is marked Applied, the app MUST save a read-only copy of the posting, the resume used for that application, and the cover letter. If no cover letter exists, the letter MUST be recorded as Not available and the posting and resume MUST still be saved.
- **FR-018**: A later edit of the posting, resume, or letter MUST NOT change the saved copy. Marking the same application Applied again MUST NOT replace the first copy.
- **FR-019**: Interview prep MUST use the saved copy when one exists, including the saved letter when that letter was saved. When no saved copy exists, interview prep MUST use the current posting and the current resume.
- **FR-020**: The app MUST replace the suggestion made 7 days after Applied. It MUST suggest one follow-up only while the current status is still Applied and that application has had no status change for 10 days. The suggestion MUST wait for approval. A status other than Applied MUST stop new follow-up suggestions.
- **FR-021**: Activity that restarts the 10 days MUST be only a status change on that application. A saved change to that application's notes, person contacted, or next step MUST NOT restart the 10 days. Work-search activities on the EDD record MUST NOT count as activity for this suggestion.
- **FR-022**: The app MUST create at most two follow-up suggestions per application. A dismissed suggestion MUST count toward the two. A suggestion already waiting MUST NOT be duplicated. The second suggestion MUST be created only after the first is approved or dismissed, and only if the status then stays Applied with no status change for another 10 days.
- **FR-023**: Setting Applied again MUST NOT create a duplicate follow-up. Follow-ups the user already approved, and their Calendar reminders, MUST be kept.
- **FR-024**: Existing applications MUST keep working. Fit score, saved copy, and other new information that does not exist for an older application MUST show Not available.
- **FR-025**: Stored data changes MUST only add new information. Existing records and names MUST NOT be removed or renamed.
- **FR-026**: This feature MUST NOT change the EDD record, exports, People, or Money.
- **FR-027**: This feature MUST NOT add a reviewer agent, job board search, Gmail sync, or automatic applying or sending.
- **FR-028**: Nothing in this feature MUST apply for a job, send a message, or save a finding, draft, fit part, follow-up, or interview item without the user's approval, except the read-only Applied copy, which is saved when the user marks the job Applied.

### Key Entities

- **Profile preferences**: Optional career goals, preferred locations, remote preference, and work authorization, stored with the existing Profile. Empty means the related check is Not checked.
- **Fit part**: One scored part of a job, either skills, experience, or career goals. It holds the score, the reason, the resume evidence, and whether the user approved or discarded it.
- **Fit score**: The calculated total for one application, the weights used, and whether it is a full Fit score or a Partial score. Older applications show Not available until a research-and-fit run creates one.
- **Fit check**: The location result and the work-authorization result for one application. Each result is a conflict warning, no conflict, or Not checked, with the posting text used when the posting stated that fact.
- **Posting safety result**: The instruction-like lines shown for one use of posting text, and the user's choice to continue or stop. The original posting is separate and unchanged.
- **Applied copy**: The read-only posting, resume, and letter saved the first time an application is marked Applied, with the date it was saved. The letter may be Not available. Applications Applied before this feature show Not available.
- **Follow-up suggestion**: A waiting follow-up for one application, created only while the status is still Applied and there has been no status change for 10 days, at most two per application, never duplicated. The second suggestion waits until the first is approved or dismissed, then requires another 10 Applied days with no status change. Approved follow-ups from before this feature remain follow-ups already on the application.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In 100% of research-and-fit runs, the run ends with research and a fit result and with no new resume comparison, cover letter, or referral request, and drafting starts only after Continue to drafting. Continue to drafting is available even while research sections or fit parts are still waiting, and drafts use only research already approved.
- **SC-002**: When career goals are filled in and the three approved part scores are known, the shown total matches skills × 0.40 + experience × 0.35 + career goals × 0.25, rounded to a whole number, in 100% of checked cases.
- **SC-003**: When career goals are empty and the two approved part scores are known, the result is labeled Partial score and the shown total matches skills × 0.53 + experience × 0.47, rounded to a whole number, in 100% of checked cases.
- **SC-004**: Every fit part shown to the user includes a reason and resume evidence, or a clear statement that the part could not be scored from the resume. No part is shown with evidence that is absent from the resume.
- **SC-005**: For every empty preferred-location, remote-preference, or work-authorization field, the related check shows Not checked, and the user can still continue to drafting.
- **SC-006**: Before Prepare, research, or interview prep sends posting text, hidden text is absent from the text that is sent, any instruction-like line is shown first, and the original posting text is unchanged in 100% of checked cases.
- **SC-007**: After the first Applied mark, later edits to the live posting, resume, or letter leave the saved copy unchanged, and interview prep uses that copy whenever it exists.
- **SC-008**: No follow-up is suggested 7 days after Applied. After 10 days with no status change, and only while the status is still Applied, at most one waiting suggestion appears. The second suggestion appears only after the first is approved or dismissed and the status then stays Applied with no status change for another 10 days. No application receives more than two suggestions, including when Applied is set again. A saved change to notes, person contacted, or next step does not delay that suggestion. A status other than Applied produces no new suggestion.
- **SC-009**: Applications saved before this feature still open with their existing posting, research, drafts, and follow-ups, and missing new information shows Not available.
- **SC-010**: Exports, the EDD record, People, and Money produce the same results after this feature as they did before it.

## Assumptions

- "Research and drafts" remains the name of the first action. The first run still researches the company. The second run, started only by Continue to drafting, writes the resume comparison, cover letter, and referral requests that the current single run writes after research.
- Continue to drafting does not wait for the user to approve research sections or fit parts. Drafts use only research already approved. Waiting findings stay visible for approval and are not treated as facts in the drafts.
- The fallback to the standard research steps still happens when the research agent cannot be used. In that case the standard steps do the company research and then the fit score, and still stop before drafting.
- Each part score is a whole number from 0 to 100. The total is calculated only from approved parts. If the user discards a part, or a part could not be scored, no total is calculated from a guessed replacement; the application says the total is not available.
- 53% and 47% are the weights the user named for the partial case. They are used as given, even though 40 and 35 rescaled would be about 53.3% and 46.7%.
- Preferred locations, remote preference, and work authorization are free text the user writes. A conflict is reported only when both the saved value and the posting text are present and they clearly disagree. If the comparison is unclear, the check shows Not checked rather than a guessed conflict.
- Remote preference is checked together with location, because both describe where the work happens. Work authorization is a separate check.
- Hidden text means characters or lines a person reading the posting would not see, including text hidden in pasted formatting. Instruction-like lines are visible lines that tell the reader or the writing service to ignore instructions, change the task, or take an action. Showing those lines waits for the user, because sending them unread would defeat the check.
- The letter saved at Applied time is the cover letter already approved for that application. If only an unapproved letter exists, the saved letter is Not available, so the copy does not treat a waiting draft as the letter that was sent.
- Interview prep uses the saved letter only when that letter was saved. It does not switch back to a later current letter unless no saved copy exists.
- Activity for the 10-day rule is only a status change on that application. Saved changes to its notes, person contacted, or next step do not restart the 10 days. EDD work-search activities stay on the EDD record and are not changed by this feature.
- A new follow-up is suggested only while the current status is still Applied. Interview, Offer, Rejected, No response, and Saved do not receive a new suggestion. A suggestion already waiting stays until the user approves or dismisses it.
- The second follow-up is not created while the first is waiting. After the first is approved or dismissed, the next 10 days are counted from that approval or dismissal, and only while the status stays Applied with no status change.
- A waiting 7-day suggestion created before this feature stays waiting, counts toward the two suggestions, and is not duplicated. Approved follow-ups stay. New suggestions follow only the 10-day rule.
- Existing research approval, claim checks, and the rule that page text is data still apply. This feature does not change how company pages are researched, beyond the posting-text check before that posting is sent.
- The writing service and search used today remain the ones used for the new fit score and for the unchanged company research.
- A reviewer agent, job board search, Gmail sync, and automatic applying are out of scope, as the user stated.
