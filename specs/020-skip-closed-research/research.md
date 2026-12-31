# Research: Skip Closed Research Sections

No Technical Context item was marked NEEDS CLARIFICATION. The decisions below settle how a later research run treats sections the user already approved or discarded.

## 1. What counts as closed on this job

**Decision**: A research section on a job is closed when that job has an approved or discarded item for the section. This includes Nothing found. The sections are What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know.

A section is open when it is waiting for Approve or Discard, failed, or has never been searched on this job.

**Rationale**: The spec closes a section after the user approves or discards it, including an empty Layoffs result. Waiting, failed, and never-searched sections still have no closed decision.

**Alternatives considered**:
- Close only sections that found results. Rejected because the user asked to skip an approved or discarded empty Layoffs result.
- Treat waiting sections as closed so a rerun leaves them alone. Rejected because Approve or Discard is still open, and later runs already replace waiting results.
- Treat a failed section as closed. Rejected because the user has not approved or discarded a finished result.

## 2. Skip the search, keep the closed item

**Decision**: On a later Research and drafts run for the same job, do not search a closed section and do not save a new waiting item for it. Approved items stay approved with the same findings, sources, and dates. Discarded items stay discarded. Waiting items are still removed at the start of the run and searched again.

**Rationale**: The spec requires a later run to leave closed sections unchanged and to search only open sections. Today's rerun already keeps approved items, then searches those topics again and can add a new waiting item. That extra search is what this feature stops. Discarded items are already kept in storage; the missing piece is refusing to search them again.

**Alternatives considered**:
- Search a closed topic and hide the new result. Rejected because the spec says not to do the search.
- Delete discarded items and search the section again. Rejected because a discard would then reopen the search the user just closed.
- Keep the older rule that a new finding for an approved topic becomes a separate waiting item. Rejected because this spec says an approved section is not searched again.

## 3. One closed-section list for every research path

**Decision**: Compute the closed sections for this job once, including discarded items, and use that list in the agent run, the standard research steps, missing-topic fill, Retry, and the covered-topic check that refuses a repeat search. Tell the agent which sections are closed and that it must not search or record them. Update the agent instruction that currently allows a new waiting item for an approved topic.

**Rationale**: Research can run through the agent, the standard steps, a fill after the agent finishes, or Retry. If only one path skips closed sections, a later path can search them again. Cash-in already skips reused company topics this way; closed sections on this job need the same kind of skip, including Interview reports and Recruiter.

**Alternatives considered**:
- Skip closed sections only in the standard steps. Rejected because a live run uses the agent first.
- Reuse the cash-in covered list as-is. Rejected because that list is only reused company topics from other jobs, not this job's approved or discarded Interview reports, Recruiter, or empty results.

## 4. Same-job discard no longer reopens that search

**Decision**: On the same job, discarding a research section closes it for later Research and drafts and Retry. This replaces the earlier same-job behavior that could search a discarded topic again, including a discarded reused company topic. Cash-in reuse across jobs stays as already specified: closing a section on one job does not close that topic on a different job.

**Rationale**: The spec is about the next search on the same job. The cash-in rule that a later job may search a topic discarded on an earlier job still applies to that later job.

**Alternatives considered**:
- Keep searching a discarded reused topic on the same job. Rejected by this spec's discard-and-rerun rule.
- Let a discard on one job close that topic for every job at the company. Rejected because the spec says closing a section on one job does not close it on a different job.

## 5. Show closed sections after the later run

**Decision**: After a later run, the job panel still shows approved research sections as Approved, including an approved Nothing found result. A discarded research section stays visible as Discarded, with no Approve, Discard, or Retry. Open sections that were searched still wait for approval, with a source and date on each shown result.

**Rationale**: The spec says a discarded section stays discarded and does not come back as a new waiting result. The current summary hides discarded items, so a skipped discarded Layoffs card could look blank. Showing Discarded keeps the section from looking unfinished.

**Alternatives considered**:
- Leave discarded items hidden. Rejected because a blank research card after a skipped search would look like a missing result.
- Recreate a waiting Nothing found item after discard. Rejected because that would reopen Approve or Discard.

## 6. Retry, drafting, and fit

**Decision**: Retry still searches only a failed section. Retry refuses a closed section. Fit scoring still runs on a later Research and drafts run. Cover letters, resume comparison, referral requests, and practice questions stay outside this skip rule.

**Rationale**: The spec limits the change to research search sections and Retry. Fit and drafting are separate work on the same job.

**Alternatives considered**:
- Skip fit when every research section is closed. Rejected because the spec does not close fit.
- Add Retry for People you know. Rejected because that control does not exist today and the spec only keeps the current failed-section Retry.

## 7. Tests and local check

**Decision**: Add pytest coverage for approved empty results, discarded empty results, approved findings, discarded findings, waiting replacement, failed rerun, Retry refusal on a closed section, and a later job that still researches a topic discarded on an earlier job. Add Vitest coverage for the approved empty result, the Discarded label, and the waiting-item warning. Manual checks use a throwaway data folder.

**Rationale**: The constitution requires automated tests. The user's example is an empty Layoffs result that is approved or discarded, then searched again.

**Alternatives considered**:
- Rely on a live search only. Rejected because automated tests must pass without spending search credits.
