# Feature Specification: Cash In on Company Research

**Feature Branch**: `018-cash-in-company-research`

**Created**: 2026-12-28

**Status**: Draft

**Input**: User description: "Add the cash-in feature to the app, it means that if user searched for a company and added a job from it, and find another job that he thinks it's a good match for him, it doesn't do some of the initial searches that you do, for example, search about the company, the people you know in that company, or layoffs, all those information. Keep those information in place, only if you already have done the research before. But if it's a new company, you need to do everything from scratch."

## Clarifications

### Session 2026-12-28

- Q: When a later job is at a company you already researched, which earlier findings should be kept without searching again? → A: Reuse what the company does, recent news, size, layoffs, and people you know. Search again for a recruiter and interview reports.
- Q: When a later job reuses company research you already approved on the earlier job, should that reused research already count as approved on the new job? → A: Keep the earlier approval. If a reused topic was approved on the earlier job, it arrives approved on the new job. If it was still waiting, it arrives waiting.
- Q: If you discarded a company topic on the earlier job, what should the later job at that company do with that topic? → A: Do not reuse the discarded result. Search that topic again for the later job.
- Q: If the newest job at a company discarded a company topic, but an older job there still has that topic approved or waiting, what should a later job do? → A: Reuse the newest approved or waiting result for that topic from any earlier job at the company. A discard on one job does not block that.
- Q: Should a later job still reuse company research when that earlier research is old? → A: Reuse kept company research only if it finished within the last 90 days. Older topics are searched again.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Reuse company research for another job at the same company (Priority: P1)

The user has already saved a job and finished company research for that company within the last 90 days. Later they find another job at the same company and save it. When they start Research and drafts on the new job, the app keeps that company research. It does not search again for what the company does, its recent news, its size, layoffs, or the people the user already knows there. Those findings stay in place on the new job, with their sources and dates.

The new job still gets the work that belongs to this posting: the posting is read, fit is scored for this role, location and work-authorization checks run, a recruiter is searched again, and interview reports for this role are still researched. Drafting still waits for Continue to drafting.

**Why this priority**: This is the cash-in. A second job at a company the user already researched should use that earlier work instead of spending the same company searches again.

**Independent Test**: Finish research on one saved job within the last 90 days. Save a second job with the same company name, start Research and drafts, and confirm the new job shows the earlier company facts, layoffs, and people the user knows, and that the run log shows those company searches were not repeated. Confirm the new job still searches for a recruiter and interview reports, and still receives a fit result for its own posting. Repeat with company research that finished more than 90 days ago and confirm those company topics are searched again.

**Acceptance Scenarios**:

1. **Given** a finished research run on a saved job that finished within the last 90 days, **When** the user starts Research and drafts on a later job whose company name matches, **Then** the app reuses the earlier company facts, recent news, size, layoffs, and people the user knows at that company, and does not search those topics again.
2. **Given** that later job, **When** the research run finishes, **Then** the reused findings are shown on the new job with the same statements, sources, and dates they already had.
3. **Given** that later job, **When** the research run finishes, **Then** the app still reads this job's posting, still produces a fit result for this role, and still checks this posting against the saved location and work authorization.
4. **Given** that later job, **When** the research run finishes, **Then** a recruiter and interview reports for this role are still researched, because those searches are done again for this job.
5. **Given** company research was reused, **When** the run ends, **Then** no resume comparison, cover letter, or referral request is written until the user clicks Continue to drafting.
6. **Given** a company topic was already found to be not found and that result finished within the last 90 days, **When** the later job reuses that topic, **Then** the new job shows not found for that topic and does not search it again.
7. **Given** company searches were skipped, **When** the run continues, **Then** those skipped searches are not counted as used, and the run stays within the existing search and time limits.
8. **Given** the only kept company research for that company finished more than 90 days ago, **When** the user starts Research and drafts on a later job at that company, **Then** those older company topics are searched again and are not reused.

---

### User Story 2 - A new company is researched from scratch (Priority: P1)

If the user saves a job at a company they have not researched before, Research and drafts does the full research, as it does today. Company facts, layoffs, people the user knows there, a recruiter, interview reports, and the fit result are all gathered for that job. Nothing is borrowed from a different company.

**Why this priority**: Cash-in applies only after research already exists. A first job at a company still needs the full first pass, or the later reuse would have nothing true to keep.

**Independent Test**: Save a job at a company with no finished research, start Research and drafts, and confirm the run searches the company, layoffs, people, and the other current research topics. Confirm a job at a differently named company does not receive another company's findings.

**Acceptance Scenarios**:

1. **Given** no finished research exists for this company, **When** the user starts Research and drafts on the job, **Then** the run researches the company from scratch, including company facts, layoffs, people the user knows there, a recruiter, and interview reports.
2. **Given** finished research exists only for a different company, **When** the user researches this job, **Then** none of the other company's findings are shown or reused.
3. **Given** two company names differ by more than letter case or extra spaces, **When** the user researches the second job, **Then** the app treats it as a new company and researches from scratch.
4. **Given** a new-company run, **When** it finishes, **Then** the current research rules still apply: findings need a source and supporting text, results wait for approval, and nothing is applied for or sent.

---

### User Story 3 - See that earlier research was reused, and keep the first job unchanged (Priority: P2)

When research is reused, the new job says which earlier job each reused topic came from and when that research finished. A reused topic keeps the approval state it had on the job it was copied from: approved stays approved, and waiting stays waiting. Each earlier job keeps its own research, approvals, and discards. A later approval or discard on the new job does not change an earlier job.

**Why this priority**: The user needs to know the company information was kept from an earlier search, and the first job's record must stay as they left it.

**Independent Test**: Approve company research on the first job within the last 90 days, research a second job at the same company, and confirm the second job names the first job, shows the earlier research date, and shows that reused research as already approved. Leave another reused topic waiting on the first job and confirm it arrives waiting on the second job. Discard a reused layoff finding on the second job and confirm the first job still shows that finding as approved.

**Acceptance Scenarios**:

1. **Given** company research is reused, **When** the new job's research finishes, **Then** the new job shows that the company research came from the earlier job and shows the date that earlier research finished.
2. **Given** the earlier job has approved, waiting, or discarded research, **When** the later job reuses the kept company findings, **Then** the earlier job's research and approval choices stay unchanged. Discarded topics are not among the kept findings.
3. **Given** a reused topic was approved on the earlier job, **When** the later job reuses it, **Then** that topic is already approved on the new job and drafts may use it.
4. **Given** a reused topic was still waiting on the earlier job, **When** the later job reuses it, **Then** that topic arrives waiting on the new job.
5. **Given** a reused finding on the new job, **When** the user approves or discards it there, **Then** only the new job's copy changes.
6. **Given** several earlier jobs at the same company have finished research, **When** the new job reuses a company topic, **Then** it copies the newest approved or waiting result for that topic and names the job that result came from.

---

### User Story 4 - Research only the company topics that were never finished (Priority: P3)

Cash-in keeps finished company research that was approved or is still waiting and that finished within the last 90 days. If an earlier run never finished a company topic, left that topic incomplete, the user discarded it, or the kept result is older than 90 days, the new job still researches that topic. A research run that is still going, or that was cancelled before it finished, is not treated as finished company research.

**Why this priority**: Reuse should not freeze a gap. The user still needs the company topics that were never actually researched.

**Independent Test**: Finish a company research run that left Layoffs incomplete, then research a second job at that company. Confirm the finished company topics are reused and Layoffs is searched for the new job. Discard Layoffs on the first job, research the second job, and confirm Layoffs is searched again and the discarded result is not copied. Cancel a first research run before it finishes, research a second job at that company, and confirm the second job researches the company from scratch.

**Acceptance Scenarios**:

1. **Given** earlier research finished some company topics and left another company topic incomplete or never researched, **When** the later job is researched, **Then** the finished topics are reused and the missing topic is researched.
2. **Given** the user discarded a company topic on an earlier job and no other earlier job still has that topic approved or waiting, **When** the later job at that company is researched, **Then** the discarded result is not reused, that topic is searched again, and the earlier job's discard stays unchanged.
3. **Given** the newest earlier job discarded a company topic and an older job at that company still has the topic approved or waiting, **When** the later job is researched, **Then** the later job reuses the newest approved or waiting result for that topic and does not search it again.
4. **Given** the only earlier research run for that company is still running, **When** the user starts research on a later job at that company, **Then** the later job does not reuse that unfinished run and researches the company from scratch.
5. **Given** the only earlier research run was cancelled or stopped before it finished, and no earlier finished company research exists, **When** the later job is researched, **Then** the company is researched from scratch.
6. **Given** the user discards a reused company topic on the new job, **When** they start Research and drafts again on that same new job, **Then** that discarded topic may be researched again, and the other reused company topics stay.

---

### Edge Cases

- What happens when the company names match except for letter case or extra spaces? The app treats them as the same company and reuses kept company research that finished within the last 90 days.
- What happens when the names are similar but not the same, such as a parent company and a named division? The app treats them as different companies and researches from scratch.
- What happens when a person is added in People for that company after the earlier research finished, and that people research is still within 90 days? The later job skips a new web search for people and checks the saved People list again so the newly added person can appear.
- What happens when the earlier job is deleted and no other job still holds that company's finished research? The later job researches the company from scratch.
- What happens when kept company research finished more than 90 days ago? The later job searches those topics again. The earlier job keeps its older findings and dates.
- What happens when kept company research finished within the last 90 days? The later job reuses it and shows the original dates and sources. It does not search those topics again.
- What happens when the earlier company research is still waiting for approval? The later job still reuses those kept findings, shows them as waiting on the new job, and does not search those topics again.
- What happens when the earlier company research was already approved? The later job shows those reused topics as approved, does not ask the user to approve them again, and does not search those topics again.
- What happens when the user discarded a company topic on an earlier job and no other job still has that topic approved or waiting? The later job does not copy that discarded result. It searches that topic again. The earlier discard stays on the earlier job.
- What happens when the newest job discarded a topic and an older job still has it approved or waiting? The later job reuses the newest approved or waiting result for that topic. The discard does not block that reuse.
- What happens when web search is not set up? Research stays unavailable, as it is today. Reuse does not start a research run by itself.
- What happens when the user runs Research and drafts again on the first job? That job's own research rules stay as they are today. A later job reuses the newest approved or waiting result for each company topic at the time the later run starts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When the user starts Research and drafts on a job, and finished company research already exists for the same company, the app MUST reuse company topics that are approved or still waiting and that finished within the last 90 days, and MUST NOT repeat the company searches for those topics.
- **FR-002**: Reused company research MUST include what the company does, recent news, size, layoffs, and people the user knows at that company. Each reused topic MUST keep its statements, sources, dates, and any not-found result. A recruiter and interview reports MUST NOT be reused.
- **FR-003**: The later job MUST still receive the research that belongs to that job: reading its posting, scoring fit for that role, checking location and work authorization for that posting, searching for a recruiter, and researching interview reports for that role.
- **FR-004**: If no reusable company research exists for the company, the app MUST research that job from scratch, including company facts, layoffs, people the user knows there, a recruiter, interview reports, and the fit result. Research that finished more than 90 days ago MUST NOT count as reusable.
- **FR-005**: Two company names MUST count as the same company only when they match after ignoring letter case and extra spaces. Any other difference MUST be treated as a new company.
- **FR-006**: Company research MUST be reused only from a research run that has finished, and only when that topic's research finished within the last 90 days. A run that is still going, cancelled, or stopped before finishing MUST NOT be reused. A kept topic that finished more than 90 days ago MUST be searched again.
- **FR-007**: If a company topic is incomplete, was never researched, has no approved or waiting result left on any earlier job, or its newest kept result finished more than 90 days ago, the app MUST research that topic again. A discarded result MUST NOT be copied to the later job.
- **FR-008**: When more than one earlier job has an approved or waiting result for the same company topic, the app MUST reuse the newest such result for that topic, but only if that result finished within the last 90 days. A discard on one job MUST NOT block reuse of an approved or waiting result that another job still holds and that is within the 90 days. If the newest kept result is older than 90 days, the later job MUST search that topic again.
- **FR-009**: A reused topic MUST keep the approval state it had on the job it was copied from. An approved topic MUST arrive approved on the new job. A waiting topic MUST arrive waiting on the new job. The new job MUST show which earlier job each reused topic came from and the date that research finished.
- **FR-010**: Reusing company research MUST NOT change the earlier job's research, approvals, or discards. Approving or discarding a reused finding on the new job MUST change only the new job.
- **FR-011**: The earlier job's research MUST stay in place. The later job MUST receive its own copy of the reused company findings.
- **FR-012**: When people research is reused, a later job MUST check the saved People list for that company again, without a new web search for people, so a person added after the earlier research can appear. When people research is older than 90 days, the later job MUST search people again.
- **FR-013**: Skipped company searches MUST NOT count as searches used. The later run MUST stay within the existing search, time, and approval rules.
- **FR-014**: Research and drafts MUST still stop after research and the fit result. Drafts MUST still start only when the user clicks Continue to drafting, and drafts MUST use only research already approved on that job, including reused company research that arrived approved.
- **FR-015**: If the user discards a reused company topic on the new job and later runs Research and drafts again on that job, the app MAY research that discarded topic again. Company topics still kept on that job MUST NOT be searched again.
- **FR-016**: If a company topic has no approved or waiting result left on any remaining job, a later job at that company MUST research that topic again. If no remaining job holds any reusable company topic, the later job MUST research the company topics from scratch.
- **FR-017**: Existing research rules MUST stay in force: findings need a source and supporting text, page text is treated as data, nothing is newly approved without the user, and nothing is applied for or sent. Carrying forward an approval the user already gave on the earlier job MUST NOT count as a new approval.
- **FR-018**: This feature MUST NOT change the EDD record, exports, People records, Money, or the rule that a new company is researched in full.
- **FR-019**: Existing jobs MUST keep the research they already have. This feature MUST NOT rewrite finished research on jobs the user does not research again.

### Key Entities

- **Company research**: The finished company-level findings for one company: what it does, recent news, size, layoffs, and people the user knows there. Each finding keeps its source, date, and approval state on the job that holds it. A recruiter and interview reports are job research, not reused company research.
- **Reusable company research**: For each company topic, the newest approved or waiting result still kept on any job for that company, and only when that result finished within the last 90 days. Discarded topics, and topics older than 90 days, are not reusable.
- **Job research**: The findings that belong to one posting, including the fit result, location and work-authorization checks, a recruiter, and interview reports for that role.
- **Reused finding**: A copy of a company finding shown on a later job, marked with the earlier job and the date that earlier research finished, and carrying the approval state it had on the earlier job.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For a later job at a company with kept company research that finished within the last 90 days, 100% of those company topics are shown from that earlier research, and none of those company topics are searched again. Kept company topics that finished more than 90 days ago are searched again. A recruiter and interview reports are searched again for that later job.
- **SC-002**: For a job at a company with no finished research, 100% of checked runs research the company from scratch, including company facts, layoffs, and people the user knows there.
- **SC-003**: A later job that reuses company research still shows a fit result for its own posting in 100% of checked runs, and drafting still starts only after Continue to drafting.
- **SC-004**: Every reused finding shows the same source and date as the earlier finding, and the later job names the job that finding came from and the date that research finished. When several jobs hold the same topic, the later job uses the newest approved or waiting result.
- **SC-005**: After research is reused, the earlier job's findings and approval choices are unchanged in 100% of checked cases. A topic approved on the earlier job arrives approved on the later job, and a waiting topic arrives waiting. A later approval or discard on the later job does not change the earlier job.
- **SC-006**: Company names that differ only by letter case or extra spaces reuse research. Company names that differ in any other way do not reuse research, in 100% of checked pairs.
- **SC-007**: An unfinished, cancelled, or still-running earlier search is never treated as finished company research. A company topic with no approved or waiting result left on any earlier job, or whose newest kept result finished more than 90 days ago, is researched on the later job, and a discarded result is not copied.
- **SC-008**: The EDD record, exports, People records, and Money show the same results after this feature as they did before it.

## Assumptions

- "Cash-in" means reusing company research the user already paid for with an earlier search, when a later job is at the same company.
- The same-company rule matches the company check already used for People at this company: letter case and extra spaces do not matter, and other spelling differences are a different company.
- Company searches to skip are what the company does, recent news, size, layoffs, and people the user knows there. A recruiter and interview reports are searched again for the later job.
- Finished research includes a topic that ended as not found. Not found is a finished result and is reused when it is approved or still waiting. A discarded topic is not reused.
- Reused findings keep the approval state they had on the earlier job. An approved topic arrives approved, and a waiting topic arrives waiting. After that, each job keeps its own later approval or discard.
- The later job checks saved People again because that list can change without a new web search. Web searches for people at the company are not repeated.
- Kept company research is reused only when it finished within the last 90 days. The 90 days are counted from the date that topic's research finished to the date the later job's research starts. A result that finished exactly 90 days earlier is still reused. Older topics are searched again. Reused findings keep their original dates.
- If the user wants company research done again, they can discard the reused topic on the new job and run Research and drafts again on that job.
- Research and drafts, Continue to drafting, fit scoring, posting safety, and approval rules stay as they are, except for skipping company searches that reusable research already covered.
- This feature does not add job-board search, automatic applying, or a new way to look up companies.
