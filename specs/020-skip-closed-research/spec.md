# Feature Specification: Skip Closed Research Sections

**Feature Branch**: `020-skip-closed-research`

**Created**: 2026-12-30

**Status**: Draft

**Input**: User description: "For the search, if any part of the search has been already discarded or approved, do not do it. For example, if the result came back with nothing for the layoffs, and I discard that information, or I approve empty results, the next time that I run the search, do not search that. Only search for anything that has approve or reject open."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Do not search a research section the user already closed (Priority: P1)

The user runs Research and drafts on a saved job. One research section comes back empty. For example, Layoffs says Nothing found. The user either discards that empty result or approves it. Later they run Research and drafts again on the same job.

The app does not search Layoffs again. The closed Layoffs result stays as the user left it: discarded stays discarded, and an approved empty result stays approved. The app searches only the research sections that still have Approve or Discard open.

The same rule applies when a section found results and the user then approved or discarded those results. A closed section is closed whether it had findings or Nothing found.

**Why this priority**: This is the requested change. Once the user has decided a research section, repeating that search wastes time and can bring back a result they already closed.

**Independent Test**: Finish research on a saved job where Layoffs is Nothing found. Discard Layoffs, run Research and drafts again, and confirm Layoffs is not searched and stays discarded. Repeat with Layoffs approved while empty, and confirm Layoffs is not searched and stays approved as Nothing found. Confirm at least one still-open research section is searched on that later run.

**Acceptance Scenarios**:

1. **Given** a research section came back as Nothing found and the user discarded it, **When** the user runs Research and drafts again on the same job, **Then** the app does not search that section and the discarded result does not come back as a new waiting result.
2. **Given** a research section came back as Nothing found and the user approved that empty result, **When** the user runs Research and drafts again on the same job, **Then** the app does not search that section and the approved empty result stays approved.
3. **Given** a research section found results and the user approved them, **When** the user runs Research and drafts again on the same job, **Then** the app does not search that section and the approved findings stay as they were.
4. **Given** a research section found results and the user discarded them, **When** the user runs Research and drafts again on the same job, **Then** the app does not search that section and those discarded findings do not reappear.
5. **Given** some research sections are approved or discarded and others still have Approve or Discard open, **When** the user runs Research and drafts again, **Then** only the still-open research sections are searched.

---

### User Story 2 - Search again only while Approve or Discard is still open (Priority: P1)

A research section that is still waiting for the user's decision is not closed. If the user runs Research and drafts again before approving or discarding that section, the app searches it again and replaces the waiting result with the new one. The page still warns that waiting results will be replaced.

A section that failed, or that has never been searched, also still has no closed decision. The app searches that section on the next research run. Retry on a failed section still searches only that failed section.

**Why this priority**: The user asked to search only what still has Approve or Discard open. Leaving waiting, failed, and never-searched sections unsearched would hide work the user has not decided.

**Independent Test**: Leave Layoffs waiting for approval, run Research and drafts again, and confirm Layoffs is searched again and the earlier waiting Layoffs result is replaced. Fail one research section, run research again, and confirm that failed section is searched. Retry the failed section and confirm only that section is searched.

**Acceptance Scenarios**:

1. **Given** a research section is still waiting for Approve or Discard, **When** the user runs Research and drafts again, **Then** that section is searched again and the waiting result is replaced.
2. **Given** a research section failed, **When** the user runs Research and drafts again, **Then** that failed section is searched again.
3. **Given** a research section failed, **When** the user chooses Retry for that section, **Then** only that failed section is searched.
4. **Given** a research section has never been searched on this job, **When** the user runs Research and drafts, **Then** that section is searched.
5. **Given** waiting research sections will be searched again, **When** the user starts Research and drafts, **Then** the page still says how many waiting items will be replaced.

---

### User Story 3 - Keep closed sections visible and unchanged after a later search (Priority: P2)

After a later research run, the user can still see each closed research section as they left it. An approved finding still shows its source and date. An approved empty result still says Nothing found and Approved. A discarded section stays discarded and is not offered again as a waiting result from that skipped search.

Research sections that were searched on the later run still wait for Approve or Discard, with a source link and date on every shown result. One closed section does not stop the other open sections from being searched.

**Why this priority**: Skipping a search is useful only if the user's earlier decision remains in place and the rest of the research still finishes.

**Independent Test**: Approve Size, discard Layoffs after Nothing found, leave Recruiter waiting, then run Research and drafts again. Confirm Size stays approved with the same findings, Layoffs stays discarded and is not searched, Recruiter is searched again, and each newly shown Recruiter result still has a source and date.

**Acceptance Scenarios**:

1. **Given** Size is approved, **When** a later research run finishes, **Then** Size still shows the same approved findings, sources, and dates.
2. **Given** Layoffs was discarded after Nothing found, **When** a later research run finishes, **Then** Layoffs is not shown as a new waiting Nothing found result.
3. **Given** one research section is closed and another is still open, **When** the later run searches the open section, **Then** the closed section does not block that search.
4. **Given** a later run searched an open research section, **When** that section is shown, **Then** each shown result still has a source link and a date, and a section with no usable source still says Nothing found.
5. **Given** every research section on the job is already approved or discarded, **When** the user runs Research and drafts again, **Then** none of those closed research sections are searched.

---

### Edge Cases

- What happens when the user approves Nothing found? That section is closed. The next research run does not search it again, and the approved empty result stays.
- What happens when the user discards Nothing found? That section is closed. The next research run does not search it again, and the empty result does not return as a new waiting item.
- What happens when a section is still waiting? Approve or Discard is still open, so the next research run searches that section again and replaces the waiting result.
- What happens when a section failed? It is not approved or discarded, so the next research run searches it again. Retry still searches only that failed section.
- What happens when the user discards a section that had findings? The next research run does not search that section and does not bring those findings back.
- What happens when every research section is closed? The later research run searches none of those closed sections.
- What happens when one open section's search fails? The other open sections are still searched. Closed sections stay closed.
- What happens on a later job at the same company? This feature covers a later research run on the same job. Reuse of company research across jobs stays as already specified for cash-in, except that a topic the user has already approved or discarded on this same job is not searched again on this job.
- What happens to drafts, fit scores, and practice questions? This feature covers the research search sections that the user approves or discards. It does not change drafting.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A research section on a job MUST be treated as closed when the user has approved it or discarded it, including when that section's result was Nothing found.
- **FR-002**: When the user runs Research and drafts again on the same job, the app MUST NOT search a closed research section.
- **FR-003**: The app MUST search a research section on a later run only when that section still has Approve or Discard open, has failed, or has never been searched on this job.
- **FR-004**: An approved research section MUST stay approved after a later research run, with the same findings, empty result, sources, and dates it already had.
- **FR-005**: A discarded research section MUST stay discarded after a later research run. The skipped search MUST NOT create a new waiting result for that section.
- **FR-006**: A research section that is still waiting for approval MUST be searched again on a later Research and drafts run, and the waiting result MUST be replaced.
- **FR-007**: Before a later Research and drafts run starts, the page MUST still say how many waiting items will be replaced.
- **FR-008**: Retry on a failed research section MUST search that failed section. Retry MUST NOT search a closed research section.
- **FR-009**: Skipping a closed research section MUST NOT prevent the app from searching the research sections that are still open.
- **FR-010**: A later research run MUST still show a source link and a date on every research result it shows. A searched section with no usable source MUST say Nothing found. A searched section whose search failed MUST say Failed and offer Retry.
- **FR-011**: The research sections covered by this rule MUST be What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know.
- **FR-012**: This rule MUST apply to Research and drafts and to Retry of a research section on that same job. It MUST NOT change cover letter, resume comparison, referral request, or practice-question drafting.

### Key Entities

- **Research section**: One searchable part of a job's research: What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, or People you know. It has findings or Nothing found, a source and date when results are shown, and a decision state.
- **Closed research section**: A research section the user has approved or discarded. A later search on the same job leaves it unchanged and does not search it again.
- **Open research section**: A research section that is still waiting for Approve or Discard, has failed, or has never been searched on this job. A later research run searches it.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In rerun checks, 100% of approved research sections, including approved Nothing found results, are left unsearched and unchanged.
- **SC-002**: In rerun checks, 100% of discarded research sections, including discarded Nothing found results, are left unsearched and do not return as new waiting results.
- **SC-003**: In rerun checks, 100% of research sections that are still waiting, failed, or never searched are searched.
- **SC-004**: Users can close an empty Layoffs result and run research again without that Layoffs search being repeated.
- **SC-005**: After a later research run, every newly shown research result still has a source link and a date, and a closed section does not block the remaining open sections.
- **SC-006**: When every research section on a job is closed, a later Research and drafts run searches none of those sections.

## Assumptions

- The user's "reject" is the existing Discard action on a research section.
- Research search sections are What it does, Recent news, Size, Layoffs, Interview reports, Recruiter, and People you know. Fit score, drafts, and practice questions are outside this request.
- An empty Nothing found result can be approved or discarded, as other research results can.
- A waiting section still has Approve or Discard open, so a later full research run searches it again and replaces the waiting result, as later runs do today.
- A failed section is not closed, because the user has not approved or discarded a finished result.
- This request is about a later search on the same job. Company-research reuse for a different job at the same company stays as already specified, except that this job's own approved or discarded research sections stay closed on this job.
- Closing a section on one job does not by itself close that topic on a different job.
- The existing search and time limits still apply to the sections that are searched.
- Automated tests will cover approved empty results, discarded empty results, approved findings, discarded findings, waiting sections, and failed sections.
