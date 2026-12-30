# Feature Specification: User Accounts and Login

**Feature Branch**: `019-user-accounts-login`

**Created**: 2026-12-29

**Status**: Draft

**Input**: User description: "Add user accounts and login to Dorood. Users can sign up, log in, log out, and reset a forgotten password, using email and password or "Continue with Google". Every page except login, signup and password reset requires a signed-in user. Signed-out visitors are redirected to login. All data (profile, termination files, checklist, journals, calendar, people, money, jobs, resumes) belongs to one user. The server checks ownership on every read, write and delete, never only in the UI. Uploaded files are private. They have no public URLs and are served only to their owner after an ownership check. Agents and background jobs, including reminders, can access only the data of the user they are running for. Login errors never reveal whether an email is registered. Repeated failed logins are rate limited. Sessions expire, and logging out ends the session on the server. Existing data is assigned to my account, not lost. A demo account with made-up data is available for recording. The login page matches the app's current design. It shows the Dorood name and one line: "For the days after a layoff." Acceptance tests: User A cannot open, edit or delete user B's records or files, even with the direct URL or ID. A signed-out request to any private API route is rejected."

## Clarifications

### Session 2026-12-29

- Q: Will Dorood be hosted online for other people, or run only on each person's own computer? → A: Each person downloads the app from git and runs their own copy on their own computer. No hosting. (Replaces an earlier answer in this session that chose hosting.)
- Q: Whose API keys do other people use? → A: Their own. The owner's keys are never shared or included in the download.
- Q: When email sending is not set up, how does someone confirm a new account or reset a forgotten password? → A: No confirmation is needed and signup works immediately. A forgotten password can be reset only with a command run on that computer.
- Q: Should Dorood handle passwords with its own code? → A: No. It must use an established authentication library or service.
- Q: Should this version include "Continue with Google"? → A: No. Login uses email and password only. (Changes the original request.)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Only signed-in users get in, and each sees only their own data (Priority: P1)

A person signs up or logs in with email and password and reaches Dorood. Everything they add belongs to them. Another signed-in person never sees it and cannot reach it, even by typing the exact address or ID of a record or file. A signed-out visitor who opens any private page is sent to login, and a signed-out request for private data is rejected.

**Why this priority**: Dorood holds termination papers, journals, money, and resumes. Accounts without enforced ownership would expose all of it, so login and ownership must arrive together.

**Independent Test**: Create users A and B, give each a record in every section and an uploaded file, then try to open, edit, and delete B's records and files as A using their direct addresses and IDs. Confirm every attempt fails and B's data is unchanged. Repeat every private request signed out and confirm each is rejected.

**Acceptance Scenarios**:

1. **Given** a visitor with no account, **When** they sign up with an email and an acceptable password, and confirm the address if email sending is set up, **Then** they can log in and see an empty Dorood of their own.
2. **Given** a registered user, **When** they log in with the correct email and password, **Then** they reach the app and see only their own data.
3. **Given** a signed-out visitor, **When** they open any page other than login, signup, or password reset, **Then** they are sent to login and no private content is shown first.
4. **Given** a visitor who was sent to login from a private page, **When** they log in, **Then** they arrive at the page they asked for.
5. **Given** a signed-out visitor, **When** they send a request directly to any private route, **Then** the server rejects it and returns no private data.
6. **Given** users A and B, **When** A requests, edits, or deletes one of B's records using its direct address or ID, **Then** the server refuses, gives the same answer it would give for a record that does not exist, and leaves B's record unchanged.
7. **Given** user B has an uploaded termination file or resume, **When** A or a signed-out visitor uses its direct address, **Then** the file is not served.
8. **Given** user A, **When** A creates or edits a record and names one of B's records in it, such as B's resume on A's application, **Then** the server refuses the change.
9. **Given** users A and B, **When** A views a list, a search, a total, or an export, **Then** none of B's data is included or counted.

---

### User Story 2 - Existing data moves to the owner's account (Priority: P1)

The person who already uses Dorood creates their account and finds everything they had: profile, checklist, journals, money, job applications, research, and resume. Nobody else can claim it.

**Why this priority**: The data already exists. Turning on accounts without a safe move would lose it or hand it to whoever signs up first.

**Independent Test**: Start with a copy of existing data and create two accounts. Confirm both are empty. Run the assign command for the owner's account and confirm every record and file is present there, with matching counts and contents, and that the other account is still empty.

**Acceptance Scenarios**:

1. **Given** existing data and the owner's new account, **When** the owner runs the assign command on that computer and names their account, **Then** every existing record and uploaded file belongs to that account.
2. **Given** existing data has not been assigned, **When** anyone signs up, with any email address, **Then** they get an empty account and cannot see or claim the existing data from inside the app.
3. **Given** existing data has not been assigned, **When** the app starts, **Then** the data stays in place, no account can see it, and the window running the app says how to assign it.
4. **Given** the move is about to change stored data, **When** it begins, **Then** a backup of the existing data has already been saved on the same computer.
5. **Given** the move is interrupted, **When** the app starts again, **Then** no record is lost or duplicated, and the move can finish.
6. **Given** the owner had a journal password, **When** they open Journals after the move, **Then** the same journal password unlocks the same entries.

---

### User Story 3 - Log out, and sessions that end (Priority: P1)

A user logs out and the session is over on the server, not just hidden in the browser. A session left alone also expires.

**Why this priority**: Without a real end to a session, a shared or lost browser keeps access to private data.

**Independent Test**: Log in, keep a copy of the session, log out, and replay a private request with the copy. Confirm it is rejected. Repeat with a session older than each time limit.

**Acceptance Scenarios**:

1. **Given** a signed-in user, **When** they log out, **Then** they are sent to login, and any later request using that session is rejected.
2. **Given** a user who logged out, **When** they press the browser's Back button, **Then** private data is not shown.
3. **Given** a session not used for 7 days, or one that began 30 days ago, **When** it is used, **Then** it is rejected and the user must log in again.
4. **Given** a session expires while a page is open, **When** the user next acts, **Then** they are sent to login with a short message that they were signed out.
5. **Given** a user signed in on two browsers, **When** they log out on one, **Then** the other stays signed in.
6. **Given** journals are unlocked, **When** the user logs out or the session expires, **Then** journals are locked again.

---

### User Story 4 - Agents and background jobs stay inside one user's data (Priority: P1)

Research, drafting, fit scoring, and reminders run for one user and use only that user's data. One user's resume, people, or earlier research never appears in another user's results.

**Why this priority**: These jobs work without a page open, so page and request checks alone do not protect them.

**Independent Test**: Give A and B jobs at the same company, with different people, resumes, and finished research. Run research and drafting for A, and process due reminders for both. Confirm A's results contain nothing from B and that each reminder goes only to its own user.

**Acceptance Scenarios**:

1. **Given** A and B both know people at a company, **When** research runs for A, **Then** only A's people are looked up.
2. **Given** B already researched a company, **When** A researches a job there, **Then** B's research and saved search results are not reused for A.
3. **Given** A and B both have due reminders, **When** reminders are processed, **Then** each is sent only to the email address saved in the profile of the user who owns the event.
4. **Given** B has no saved email address, **When** B's reminder is due, **Then** it is not sent to anyone else's address.
5. **Given** a run belongs to B, **When** A tries to view, cancel, approve, or download from it by its direct ID, **Then** the server refuses.
6. **Given** A starts a run and logs out, **When** the run continues, **Then** it still uses only A's data, and A sees the result at the next login.
7. **Given** a background job has no known user, **When** it tries to read or change user data, **Then** it does nothing and the problem is logged without private content.

---

### User Story 5 - Login that does not leak or allow guessing (Priority: P2)

A failed login says the same thing whether the email is registered or not. Repeated failures are slowed down.

**Why this priority**: Knowing that someone has an account here reveals that they were laid off. Unlimited guessing defeats passwords.

**Independent Test**: With email sending set up, compare login, signup, and password-reset responses for registered and unregistered addresses. Then fail repeatedly for each and confirm the limit starts at the same point with the same message.

**Acceptance Scenarios**:

1. **Given** an unregistered email, a wrong password, or an account still waiting for its emailed confirmation, **When** login fails, **Then** the message is the same: "Email or password is incorrect."
2. **Given** registered and unregistered addresses, **When** login fails for each, **Then** the response times are close enough, within the limit in FR-018, that they do not reveal which is registered.
3. **Given** 5 failed logins for one email address within 15 minutes, **When** another attempt is made, **Then** it is refused for 15 minutes with a message to try again later, whether or not the address is registered.
4. **Given** 20 failed logins from one source within 15 minutes across any addresses, **When** another attempt is made from that source, **Then** it is refused for 15 minutes.
5. **Given** an address is limited, **When** its owner resets the password, **Then** they can log in again.
6. **Given** someone asks for a reset with an address that is already registered, **When** the page responds, **Then** it shows the same message as for an unregistered address. Signup does the same when email sending is set up.
7. **Given** email sending is not set up, **When** someone signs up with an address that is already registered, **Then** no account is created or changed, and the page says the account could not be created and suggests logging in.

---

### User Story 6 - Reset a forgotten password (Priority: P2)

A user who forgot their password asks for a reset link by email, chooses a new password, and logs in. If email sending is not set up, they reset it with a command run on the computer where Dorood runs.

**Why this priority**: Without it, a forgotten password locks a user out of their records for good.

**Independent Test**: Request a reset, use the emailed link, set a new password, and confirm the old password, the used link, and earlier sessions no longer work. Turn email off, reset with the command, and confirm the same.

**Acceptance Scenarios**:

1. **Given** email sending is set up, **When** a reset is requested for any address, **Then** the page says a link will arrive if the address has an account.
2. **Given** a registered address, **When** a reset is requested, **Then** a link that works once and lasts 1 hour is emailed to it.
3. **Given** a valid link, **When** the user sets an acceptable new password, **Then** the old password stops working and every existing session for that account ends.
4. **Given** an expired, used, or changed link, **When** it is opened, **Then** it is refused and the user can request another.
5. **Given** a newer link was requested, **When** the older one is used, **Then** it is refused.
6. **Given** a user has a separate journal password, **When** they reset the account password, **Then** the journal password and entries are unchanged.
7. **Given** email sending is not set up, **When** the password reset page opens, **Then** it shows how to reset the password with a command on that computer, and says the same for every address.
8. **Given** the reset command is run for an account, **When** an acceptable new password is typed, **Then** it is not shown on screen, the old password stops working, and every existing session for that account ends.

---

### User Story 7 - A login page that looks like Dorood (Priority: P2)

The login page uses the app's current look. It shows the name Dorood and one line: "For the days after a layoff."

**Why this priority**: It is the first screen every person sees, and it will be in the recording.

**Independent Test**: Open login, signup, and password reset at 375px and 1440px and compare them with the current app's type, colors, fields, and buttons.

**Acceptance Scenarios**:

1. **Given** a signed-out visitor, **When** login opens, **Then** it shows "Dorood", the line "For the days after a layoff.", email and password fields, Log in, and links to sign up and reset a password.
2. **Given** login, signup, or password reset, **When** it is shown, **Then** the navigation to private sections is not shown.
3. **Given** a 375px or 1440px wide screen, **When** these pages open, **Then** every control is visible and usable without sideways scrolling.
4. **Given** a keyboard or screen-reader user, **When** they use these pages, **Then** every field has a label, focus is visible, and errors are announced.
5. **Given** a signed-in user, **When** they open login or signup, **Then** they are taken to the app.
6. **Given** a signed-in user, **When** they look at the navigation, **Then** Log out is available on wide and narrow screens.

---

### User Story 8 - A demo account for recording (Priority: P3)

The owner logs in to a demo account filled with made-up data and records a video without showing anything real.

**Why this priority**: It supports the video and does not block private use.

**Independent Test**: Create the demo account, open every section, and confirm each has believable made-up content and none of the owner's data. Change things, reset it, and confirm the original demo content returns and other accounts are untouched.

**Acceptance Scenarios**:

1. **Given** the owner creates the demo account, **When** they log in to it, **Then** every section has made-up content, including a job with finished research, a fit score, and drafts.
2. **Given** the demo account, **When** any section is viewed, **Then** no real person's name, contact details, resume, or records appear.
3. **Given** the demo account was changed during a recording, **When** the owner resets it, **Then** its starting content returns and no other account changes.
4. **Given** the demo account has reminders, **When** they are due, **Then** no email is sent.
5. **Given** the demo account was never created, **When** someone tries to log in to it, **Then** it does not exist and no default password works.

---

### User Story 9 - Download Dorood and use it with your own keys (Priority: P2)

Someone else downloads Dorood, follows the setup steps, and runs it on their own computer. They add their own API keys if they want the AI and research features. Nothing of the owner's comes with the download.

**Why this priority**: The owner wants to share the app without sharing their keys or data. It depends on accounts being finished first.

**Independent Test**: On a computer that has never run Dorood, download it, follow only the README, and create an account. Confirm the app is empty and works without AI keys, then add keys and confirm the AI features use them.

**Acceptance Scenarios**:

1. **Given** a fresh download, **When** its files and history are searched, **Then** they contain none of the owner's API keys, records, files, or personal details.
2. **Given** a fresh download, **When** a person follows the README, **Then** the app starts on their computer with no existing data.
3. **Given** no API keys were added, **When** the person uses the app, **Then** everything that does not need AI or web research works, and features that need a key say which one is missing and how to add it.
4. **Given** the person adds their own keys to their private settings, **When** they use AI or research, **Then** only those keys are used.
5. **Given** a running copy, **When** another computer tries to connect to it, **Then** the connection is refused.
6. **Given** the person downloads a newer version, **When** they start it, **Then** their accounts, data, and keys are still there.

---

### Edge Cases

- What happens when two users have the same company, person, or file name? Each keeps their own record. Neither is told about the other's.
- What happens when a record belongs to a user only through another record, such as a note on a task, a contact on a person, or a finding on a job? The server checks the owner of the parent record before any read, change, or delete.
- What happens to data that has no parent record, such as the text pasted into Prepare before a job is saved? It belongs to the user who started it.
- What happens when a user types the email with different letter case or extra spaces? It is treated as the same address.
- What happens when email sending is not set up? Signup works immediately without confirmation, and a forgotten password is reset with a command on that computer.
- What happens when email sending is set up later? Existing accounts keep working without confirming. New accounts must confirm.
- What happens when email is set up but sending fails? The page gives the same message for every address, and the reset command still works.
- What happens when the confirmation link expires or is lost? The person can ask for a new one from signup, with the same message for every address.
- What happens when a page asks to return to an address outside Dorood after login? The request is ignored and the user goes to the app's first page.
- What happens when the owner used the app on the day accounts are turned on and an agent run was in progress? The run is marked as stopped, as it is today after a restart, and still belongs to the owner.
- What happens when a reminder email links to an event and the user is signed out? They log in first, then see the event. A different user who follows the link does not see it.
- What happens when an API key is wrong or has run out of credit? The feature says it is unavailable. The key is never shown, and nothing else stops working.
- What happens when an emailed link is opened on a different computer or phone? It works only on the computer running that copy of Dorood, and the email says so.
- What happens when a file's record exists but the file is missing? The owner sees a clear message. Other users get the same answer as for a file that does not exist.

## Requirements *(mandatory)*

### Functional Requirements

**Accounts and login**

- **FR-001**: Users MUST be able to sign up, log in, log out, and reset a forgotten password using an email address and password.
- **FR-002**: Email and password MUST be the only way to log in. Signup and login MUST work in a fresh download without setting up any outside service.
- **FR-003**: An email address MUST belong to at most one account, ignoring letter case and surrounding spaces.
- **FR-004**: When email sending is set up, a new email-and-password account MUST NOT be usable until its address is confirmed through an emailed link that works once and lasts 24 hours. When it is not set up, the account MUST be usable immediately and MUST be recorded as unconfirmed.
- **FR-006**: Passwords MUST have at least 12 characters and MUST NOT be on a list of commonly used passwords. Stored passwords MUST NOT be recoverable by anyone, including the person running the app.
- **FR-005**: Storing and checking passwords, and creating and checking sessions, confirmation links, and reset links, MUST be done by an established, actively maintained authentication library or service. Dorood MUST NOT contain its own code for these. The reset command MUST use the same library or service.
- **FR-007**: A password reset link MUST work once, expire after 1 hour, and stop working when a newer link is requested. A command run on the same computer MUST also be able to reset an account's password, and MUST be the only way when email sending is not set up. The new password MUST NOT be shown or logged. Setting a new password MUST end every existing session for that account.

**Access and ownership**

- **FR-008**: Every page except login, signup, and password reset MUST require a signed-in user. The email-confirmation step counts as part of signup. Signed-out visitors MUST be sent to login, and returned to the page they asked for after logging in, only if it is inside Dorood.
- **FR-009**: The server MUST reject every signed-out request to a private route. A route MUST be private unless it is needed to sign up, log in, or reset a password.
- **FR-010**: Every profile, termination file, checklist, journal, calendar event, reminder, person, money record, job, resume, agent run, finding, draft, question, suggestion, saved search result, and personal setting MUST belong to exactly one user.
- **FR-011**: The server MUST check ownership on every read, write, and delete, including lists, searches, totals, exports, downloads, and records reached through a parent record. Hiding something in the interface MUST NOT count as a check.
- **FR-012**: A request for another user's record or file MUST get the same answer as a request for one that does not exist.
- **FR-013**: The server MUST refuse a change that would link one user's record to another user's record.
- **FR-014**: Uploaded and generated files MUST have no public address. They MUST be served only to their owner, after an ownership check on each request, and MUST NOT be kept by shared caches.

**Agents and background jobs**

- **FR-015**: Every agent run and background job MUST run for one named user and MUST read and change only that user's data. Without a named user it MUST NOT touch user data.
- **FR-016**: Reuse of company research and saved search results MUST stay within one user's data.
- **FR-017**: A reminder MUST be sent only to the email address saved in the profile of the user who owns the event. If that user has none saved, it MUST NOT be sent.

**Login protection and sessions**

- **FR-018**: Login and password-reset responses MUST NOT reveal whether an address is registered, through their message or their response time. The same MUST hold for signup when email sending is set up. Over 50 tries each, the typical response time for registered and unregistered addresses MUST differ by less than 100 milliseconds.
- **FR-019**: After 5 failed logins for one address, or 20 from one source, within 15 minutes, further attempts MUST be refused for 15 minutes. The limit MUST behave the same for registered and unregistered addresses and MUST survive an app restart. Completing a password reset MUST clear the limit for that address.
- **FR-020**: Requests for confirmation and reset emails MUST be limited to 3 per address per hour, with no visible difference when the limit is reached.
- **FR-021**: A session MUST expire after 7 days without use and no later than 30 days after login.
- **FR-022**: Logging out MUST end that session on the server. A copy of an ended or expired session MUST be rejected.
- **FR-023**: Logging out or expiry MUST lock journals again. Each user MUST have their own journal password, separate from the account password.
- **FR-024**: Passwords, session values, emailed links, and API keys MUST NOT appear in logs, agent run logs, or error messages.

**Existing data**

- **FR-025**: All existing data and files MUST be assigned to the account the owner names in a command run on that computer. Signing up with a particular address MUST NOT claim them, and no other account may see them.
- **FR-026**: Existing data MUST be backed up on the same computer before the move changes it. The move MUST happen once, MUST be safe to restart after an interruption, and MUST confirm that record and file counts match before it is reported as finished.
- **FR-027**: The owner's existing journal password, approvals, dates, and research MUST stay as they were.

**Demo account**

- **FR-028**: The owner MUST be able to create a demo account and reset it to its starting content. It MUST contain only made-up data in every section and MUST follow the same ownership rules as any account.
- **FR-029**: The demo account MUST NOT exist until the owner creates it with a password they choose. No demo password may be stored in the code. It never needs email confirmation. The app MUST NOT send email for the demo account.

**Design**

- **FR-030**: Login MUST show the name "Dorood" and the line "For the days after a layoff." Login, signup, and password reset MUST match the app's current design, reuse its existing controls, meet the project's contrast rules, and work at 375px and 1440px.
- **FR-031**: Log out MUST be reachable from every signed-in page on wide and narrow screens.

**Sharing the app**

- **FR-034**: A person MUST be able to download Dorood, follow the README, and run it on their own computer without containers and without help from the owner.
- **FR-035**: Each copy MUST use only the API keys its own user adds to that copy's private settings. The app MUST NOT contain, fall back to, or ask for the owner's keys.
- **FR-036**: Without a key, the features that need it MUST say which key is missing and how to add it. Everything else MUST work.
- **FR-037**: Every copy MUST accept connections only from the computer it runs on, and MUST reject changes sent by other websites through a signed-in user's browser.
- **FR-038**: Before the app is shared, its files and full history MUST be checked for API keys, private files, and the owner's personal details, and anything found MUST be removed.
- **FR-039**: Accounts, data, and private settings MUST stay outside what is shared, and MUST survive updating to a newer version.
- **FR-040**: The README MUST cover setup, adding keys, and updating. `docs/SECURITY.md` MUST describe login, what stays on the computer, and that the app must not be hosted without encryption of stored files.

**Verification**

- **FR-032**: Automated tests MUST show that user A cannot open, edit, or delete user B's records or files using a direct address or ID, for every kind of record in FR-010.
- **FR-033**: Automated tests MUST send a signed-out request to every private route and confirm it is rejected. A newly added route MUST be included without anyone having to remember to add it.

### Key Entities

- **User**: A person with an account. Has one email address, whether it is confirmed, one password, and whether it is the demo account. Owns all of their data.
- **Session**: One signed-in browser for one user, with a start time, a last-used time, and an end.
- **Emailed link**: A one-time, expiring link that confirms an address or resets a password for one user.
- **Login attempt record**: Recent failures for an address or a source, used only to limit guessing.
- **Owned record**: Any record or file listed in FR-010. It has exactly one owner, directly or through its parent record.
- **Unclaimed data**: The data that existed before accounts. It is visible to nobody until the owner assigns it to an account.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of attempts by one user to open, edit, or delete another user's records or files by direct address or ID are refused, across every kind of record, and the other user's data is unchanged.
- **SC-002**: 100% of private routes reject a signed-out request, and 100% of private pages send a signed-out visitor to login without showing private content.
- **SC-003**: After the move, the owner's account holds 100% of the records and files that existed before, with the same contents, and every other account holds none of them.
- **SC-004**: In checks with two users at the same company, no agent result, draft, search reuse, or reminder contains or uses the other user's data.
- **SC-005**: A logged-out or expired session is rejected in 100% of replayed requests.
- **SC-006**: For registered and unregistered addresses, login and reset show identical messages, as does signup when email sending is set up, and the login limit starts at the same attempt.
- **SC-007**: A new user can sign up, confirm their address if that is required, and reach the app in under 3 minutes. A returning user can log in within 30 seconds.
- **SC-008**: A user who forgot their password can regain access within 5 minutes of asking for a link.
- **SC-009**: The demo account shows made-up content in all 8 sections with no real personal data, and can be returned to its starting content in under 1 minute.
- **SC-010**: All existing features give the owner the same results after accounts are added as before.
- **SC-011**: A search of the shared files and their full history finds none of the owner's API keys, private files, or personal details.
- **SC-012**: A person who has never used Dorood can go from download to a running login page in under 15 minutes using only the README.

## Assumptions

- Each person runs their own copy on their own computer. Hosting Dorood online, and encrypting stored files, are not part of this feature.
- Copies are separate. Accounts and data in one copy do not exist in another, and the owner cannot see anyone else's copy.
- Login protects data inside the app. Someone who can open the files on that computer directly can still read them, except journals.
- Setup is supported on macOS, as the project requires. Other systems are not tested in this feature.
- Making the shared repository public is the owner's action, after the check in FR-038.
- "My account" means the account the owner names in the assign command. Being able to run commands on the computer is treated as proof of being its owner, for both assigning data and resetting passwords.
- Anyone who can open the app can sign up. There are no invitations, roles, teams, shared records, or administrator view of other users' data.
- Without email sending, signup cannot hide that an address is already registered in that copy. This is accepted because only people using that computer can reach the page.
- The limits chosen here (12-character passwords, 7-day and 30-day sessions, 5 and 20 failed logins, 15-minute waits, 1-hour and 24-hour links) are defaults the request did not set.
- The account email is for login. The profile email stays separate and is still where reminders go.
- The authentication library or service is chosen during planning. It must work in a fresh download without an account or key from another company, so that signup works immediately. The owner has approved adding it as a dependency.
- Ownership checks and login limits are Dorood's own rules and may be its own code.
- FR-005 covers account login only. The existing journal password is not changed by this feature.
- The journal password stays as a second lock. It cannot be recovered through the account password reset.
- Accounts in the same copy share the API keys set up for that copy. Limits per user are not part of this feature.
- Starting a new research run in the demo account works as in any account and spends credits. The finished example is there so a recording does not need one.
- Changing an account email, deleting an account, two-step login, and signing in with Google or any other provider are not part of this feature.
- Email sending is optional and uses the app's existing email service.
