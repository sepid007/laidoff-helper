# Research: Cash In on Company Research

## 1. Copy kept findings onto the later job

**Decision**: When Research and drafts starts, copy each reusable company topic onto the later application as its own research item. The earlier job keeps its original items.

**Rationale**: The spec requires the earlier job to stay unchanged, and a later approve or discard to affect only the later job. Separate copies give each job its own approval state. Drafts already read approved items on the application being drafted, so a copied approved topic can be used without a new approval step.

**Alternatives considered**:
- Point the later job at the earlier job's items. Rejected because a discard on the later job would change the earlier record, and deleting the earlier job would remove the later job's research.
- A shared company-research table. Rejected as extra storage for a local app with tens of applications. Copies in the existing item list are enough.

## 2. Which topics are reusable

**Decision**: Reuse only these finished topics: What it does, Recent news, Size, Layoffs, and People you know. Always research a recruiter and interview reports again for the later job. Fit scoring and posting checks also run for the later job.

**Rationale**: This matches the clarification. Recruiter and interview reports stay job-specific.

**Alternatives considered**:
- Reuse the recruiter too. Rejected by the clarification.
- Reuse interview reports. Rejected because reports often depend on the role.

## 3. Same company

**Decision**: Two company names are the same company when they match after trimming, collapsing repeated spaces, and ignoring letter case. Any other difference is a new company.

**Rationale**: The spec says letter case and extra spaces do not matter, and similar names such as a parent company and a division stay different. Today's People match already trims and ignores case. Collapsing repeated spaces covers the spec's extra-spaces rule without treating different spellings as the same company.

**Alternatives considered**:
- Use today's People match only, which trims the ends and ignores case. Rejected because the spec also ignores extra spaces inside the name.
- Fuzzy or substring matching. Rejected because "First American" and "First American Trust" would be mixed together.

## 4. Which earlier results can be copied

**Decision**: A topic is reusable only when all of these are true:
- It belongs to a research run whose state is `finished`.
- The topic has no incomplete reason.
- The item is `approved` or `waiting`.
- The run's finish date is no more than 90 days before the later run's start date. A finish date exactly 90 days earlier is still reusable.
- It is the newest such result for that topic across jobs at the same company.

Cancelled, failed, time-limited, and still-running runs are not sources. A not-found result with no incomplete reason is reusable. A discarded result is not copied. If the newest job discarded a topic and an older job still has an approved or waiting result within 90 days, the older result is reused.

**Rationale**: The spec refuses unfinished runs, discarded results, and research older than 90 days, and it reuses the newest kept result even when another job discarded the topic.

**Alternatives considered**:
- Reuse any run that is no longer running. Rejected because a cancelled or time-limited run stopped before finishing.
- Count 90 days from the source page date. Rejected because the spec counts from the date the topic's research finished.

## 5. The 90-day clock

**Decision**: Use local calendar dates. Count from the local date of the source run's finish time to the local date the later research starts. Store that finish date on the copied item so a later reuse still uses the original finish date, not the copy date.

**Rationale**: The spec counts from the date research finished to the date the later job's research starts. Keeping the original finish date stops a copy from restarting the 90 days.

**Alternatives considered**:
- Count from the later job's copy time. Rejected because a chain of copies could keep old research alive past 90 days.
- Use UTC dates. Rejected because the rest of Jobs uses the local date.

## 6. Skip the searches, keep the other work

**Decision**: Before the agent or the standard steps search, mark reused topics as already covered. The run does not search those topics and does not count a search for them. It still reads the posting, scores fit, checks location and work authorization, and searches for a recruiter and interview reports. Drafting still waits for Continue to drafting.

**Rationale**: The spec skips only the company searches that reusable research already covered. The existing research limits, claim checks, and approval rules stay in force for the searches that still run.

**Alternatives considered**:
- Let the agent decide whether to search a reused topic. Rejected because the spec says those topics are not searched again.
- Skip fit scoring when company research is reused. Rejected because fit belongs to the new posting.

## 7. People added after the earlier research

**Decision**: When People you know is reused within 90 days, do not search the web for people. Check the saved People list again. Keep earlier people who are still saved for that company, and add a person saved for that company after the earlier research. The added person uses the name, company, and how-known text already stored in People. No email, phone, or notes are copied into the research item.

**Rationale**: The spec wants a newly added person to appear without a new web search, and People details sent onward stay limited to name, company, and how known.

**Alternatives considered**:
- Copy the earlier people list unchanged. Rejected because a person added later would be missing.
- Search the web for people again. Rejected by the spec when the earlier people research is still within 90 days.

## 8. What the later job shows

**Decision**: Each reused section shows that it was reused, the earlier job's company and position, and the date that research finished. An approved copy shows as approved. A waiting copy shows as waiting. The run log records each reused topic and does not list a search for it.

**Rationale**: The spec requires the later job to name the source job and the finish date, and the independent test checks that the log shows those company searches were not repeated.

**Alternatives considered**:
- Reuse silently. Rejected because the user could not tell old company research from a new search.

## 9. Reruns and storage

**Decision**: Add reuse details inside the existing research item data. Do not add a table or rename existing records. On a later Research and drafts run for the same job, keep company topics still approved or waiting on that job when they are still within 90 days, and search again only topics that job discarded or that are no longer reusable.

**Rationale**: Stored changes can add fields without rewriting existing research. The spec lets a discarded topic be researched again on that job, and keeps the other reused topics.

**Alternatives considered**:
- A new company-research table. Rejected under the simplicity principle. The existing items already hold topic, state, sources, and dates.
- Refresh reused topics on every rerun. Rejected because the spec keeps reused topics in place unless the user discards them or they pass 90 days.

## 10. Unchanged areas

**Decision**: Do not change the EDD record, exports, People records, or Money. A new company, or a company whose only kept research is older than 90 days, is researched from scratch for the company topics.

**Rationale**: The spec keeps those areas unchanged and requires a full company search when no reusable research exists.

**Alternatives considered**: None that meet the spec.
