# LaidOff Helper

A private web app for the weeks after a layoff. It runs on your own Mac and keeps your paperwork, money, contacts, and job search in one place.

**Contents**

- [About this repo](#about-this-repo)
- [Why use this?](#why-use-this)
- [Who is it for?](#who-is-it-for)
- [What makes it different?](#what-makes-it-different)
- [A quick look](#a-quick-look)
- [What it does](#what-it-does)
- [Architecture](#architecture)
- [What's stored?](#whats-stored)
- [Security and cybersecurity checks](#security-and-cybersecurity-checks)
- [Prerequisites](#prerequisites)
- [Running locally](#running-locally)
- [Accounts](#accounts)
- [Updating](#updating)
- [Commands](#commands)
- [Project layout](#project-layout)
- [Deployment](#deployment)
- [Continuous integration](#continuous-integration)

## About this repo

This repo holds the whole app: a React frontend, a FastAPI backend, their tests, and the written spec for each feature. Data is kept in SQLite files on your computer.

Each person downloads the app and runs their own copy, with their own API keys. It is not hosted anywhere. People who share one computer can each have an account, and each sees only their own data. The app itself shows the name "Dorood".

## Why use this?

After a layoff, several things need attention at once: signing papers, filing for unemployment, working out how long your money will last, and applying for jobs. They usually end up spread across folders, spreadsheets, and email.

LaidOff Helper puts them together, so one entry can be used in several places. For example, an application you log also fills in your weekly work-search record, and a follow-up with a contact also appears on your calendar.

## Who is it for?

- People who were recently laid off and want one private place to stay organized.
- People in California who certify with the EDD (the state unemployment office). The work-search record and certification reminders are built around EDD.
- Developers who want to run or change a local-first app that uses an AI agent.

It is not for teams sharing records, and it is not ready to be put on the internet. See [Deployment](#deployment).

## What makes it different?

- **Local first.** Your records stay in a folder on your Mac. The app refuses to start on a public network address.
- **You approve what the AI writes.** Research, scores, and drafts wait for your approval. The app never applies for a job, messages a contact, or sends anything to EDD.
- **Claims are checked.** Research findings need a source and supporting text copied from it. Resume evidence that isn't in your resume is rejected.
- **Your keys, your data.** The download has no API keys in it, and the app uses only the ones you add.
- **It works without AI.** Without API keys you can still use the checklist, journals, calendar, money runway, contacts, applications, and EDD record.

## A quick look

These screenshots use made-up data.

**Jobs: every application and its status**

![Jobs page listing four sample applications with their status and date applied](docs/screenshots/jobs.png)

**EDD record: work-search activity by week, with missing details marked**

![EDD record grouped by week, with one missing contact marked in red](docs/screenshots/edd-record.png)

**Money: how long your money lasts, with and without unemployment**

![Money runway showing 16 weeks covered with unemployment and 13 weeks without](docs/screenshots/money.png)

**People: who you contacted and when to follow up**

![People page listing three sample contacts and their next follow-up dates](docs/screenshots/people.png)

## What it does

| Page | What you can do |
| --- | --- |
| **Profile** | Save your name, last employer, last day, contact details, and job preferences. A name is required before the other pages open. |
| **Termination files** | Upload, open, and delete layoff paperwork, up to 10 MB per file. |
| **First-week checklist** | Start with three tasks, add your own, set a status, and keep notes. |
| **Journals** | Write one password-protected entry per day, up to 1,000 words. You can dictate if your browser supports it. |
| **Calendar** | Track reminders, calls, and interviews, see federal holidays, and get email reminders. |
| **Money** | See your runway week by week, try what-if changes to bills, choose spending to cut, and draft hardship letters. Estimates only, not financial advice. |
| **People** | Keep contacts, log each conversation, and schedule follow-ups. |
| **Jobs** | Track applications and resumes, research companies, draft letters, prepare for interviews, and export your EDD record as PDF or CSV. |

## Architecture

```mermaid
flowchart LR
    subgraph mac["Your Mac"]
        browser["Browser<br/>React app"]
        vite["Vite server<br/>127.0.0.1:5173"]
        api["FastAPI<br/>127.0.0.1:8000"]
        loop["Reminder loop<br/>every 60 seconds"]
        accounts[("accounts.db<br/>logins")]
        db[("One laidoff.db<br/>per account")]
        files[("One uploads folder<br/>per account")]
    end
    openai["OpenAI<br/>writing and research"]
    tavily["Tavily<br/>web search"]
    resend["Resend<br/>email"]
    langfuse["Langfuse<br/>optional tracing"]
    pages["Job posts and<br/>public web pages"]

    browser --> vite
    vite -- "/api" --> api
    api --> accounts
    api --> db
    api --> files
    api --- loop
    loop --> resend
    api --> openai
    api --> tavily
    api --> pages
    api -.-> langfuse
```

### Web

The frontend is a single-page app built with React 18, TypeScript, and Vite. Each page has its own `#` address, such as `#jobs`. In development, Vite passes every `/api` request to the backend.

### Installed app

There is no installed version: no desktop app, phone app, or installable web app. You use it in a browser while the two local servers are running.

### Sign in

Every page needs a login with an email and a password. Signed-out visitors see only the login, signup, and password reset pages. Passwords and sessions are handled by the [fastapi-users](https://github.com/fastapi-users/fastapi-users) library.

- A login ends after 7 days without use, and after 30 days at most. **Log out** ends it on the server.
- After 5 failed logins for one email within 15 minutes, more tries are refused for 15 minutes.
- Without email set up, signup works at once. With `RESEND_API_KEY`, a new account is confirmed by an emailed link.

Journals also have their own password, separate from the login. They lock when you log out or the backend restarts. A forgotten journal password cannot be recovered. Resetting it deletes every entry.

### API

The backend is a FastAPI app with all routes under `/api`. While it is running and you are logged in, you can browse every route at <http://127.0.0.1:8000/docs>. Log in at <http://127.0.0.1:5173> first. Every route except the login ones needs a session.

| Area | Main routes |
| --- | --- |
| Accounts | `/api/auth` |
| Profile | `/api/profile` |
| Termination files | `/api/files` |
| Checklist | `/api/checklist` |
| Journals | `/api/journals` |
| Calendar and email | `/api/events`, `/api/reminders/failed`, `/api/email/test` |
| Money | `/api/money` |
| People | `/api/people`, `/api/contacts`, `/api/follow-ups` |
| Jobs | `/api/jobs/applications`, `/api/jobs/resumes`, `/api/jobs/activities`, `/api/jobs/edd`, `/api/jobs/certification` |
| Job agent | `/api/jobs/agent`, `/api/jobs/applications/{id}/agent` |

### Fill from link

Paste a job link under **Prepare with AI** and the app fills in the application form.

1. The link is checked. Only `http` and `https` links are accepted, and addresses such as `localhost` are refused.
2. The backend reads the page. If it needs a sign-in or can't be read, you are asked to paste the job description instead.
3. If the page includes structured job data (`JobPosting`), the fields come from that.
4. If the company or position is still missing, OpenAI reads the text and returns only what it states.
5. If the posting contains text that looks like instructions to an AI, you are shown those lines and must confirm before continuing.
6. You review the fields and save. Nothing is saved as an application until you do.

This feature needs `OPENAI_API_KEY`, even for pages with structured job data.

### Research agent

Research is run by an agent built with LangGraph. It chooses one tool at a time: search the web, open a page, look through your contacts, read the posting or resume, record a finding, or ask you a question.

```mermaid
flowchart LR
    start(["Start research"]) --> agent["Agent picks<br/>one action"]
    agent --> tools["Tool runs and<br/>is logged"]
    tools --> agent
    agent -- "keeps failing" --> fallback["Standard research<br/>steps"]
    tools -- "finished or<br/>limit reached" --> save["Save findings"]
    fallback --> save
    save --> fit["Score the fit"]
    fit --> gate["You approve<br/>or discard"]
    gate --> draft["Continue to<br/>drafting"]
```

Each run stops at 15 searches, 20 pages, 60 actions, or 10 minutes. Company research from the last 90 days is reused for other jobs at the same company, and search results are cached for 7 days.

### Data

Each account has its own SQLite file and its own folder of uploads. By default everything is in:

```text
~/Library/Application Support/LaidOff Helper/
├── accounts.db          Emails, password hashes, and logins
├── accounts.key         Signs emailed links
├── users/
│   └── <account id>/
│       ├── laidoff.db   That person's records
│       └── uploads/     That person's files
└── backups/             Copies made before data is moved or replaced
```

Set `LAIDOFF_DATA_DIR` to use another folder. Tables are created, and older databases updated, each time the backend starts.

### Infrastructure

There is none to manage: no cloud servers, containers, or hosted database. The app uses these outside services:

| Service | Used for | Required? | What is sent |
| --- | --- | --- | --- |
| OpenAI | Filling forms, research, scoring, and drafting | For AI features | Job posts, resume text, career goals, web page text, and relevant contacts' names, companies, and how you know them. For Money help: document text, or the bill details and reason for a letter. |
| Tavily | Web search | For web research | Search queries, after a privacy check |
| Resend | Reminders and account emails | For email | Your email address, and either the event's title, date, and time or an account link |
| Langfuse | Tracing agent runs | No | Masked run details. Runs that use a resume are never traced. |
| Google Fonts | The Inter font | No | A normal browser font request |

Dictation uses your browser's speech recognition, which may send audio to an outside service. The app tells you before it starts.

## What's stored?

Each account's `laidoff.db` has 37 tables. These diagrams show how they relate, with only the key columns. The full definitions are in [`backend/app/db.py`](backend/app/db.py).

Solid lines are enforced by the database. Dotted lines are links kept only by the app.

### Jobs and the research agent

```mermaid
erDiagram
    jobs_resumes |o--o{ jobs_applications : "used by"
    jobs_applications ||--o{ jobs_status_changes : "has history"
    jobs_applications ||--o| jobs_fit_scores : "has score"
    jobs_applications ||--o| jobs_fit_checks : "has checks"
    jobs_applications ||--o| jobs_applied_copies : "has saved copy"
    jobs_applications ||--o{ jobs_followup_suggestions : "suggests"
    jobs_applications |o--o{ agent_runs : "has runs"
    jobs_applications ||--o{ agent_items : "has results"
    jobs_applications ||--o{ agent_questions : "has questions"
    jobs_applications ||--o{ agent_suggestions : "has suggestions"
    jobs_status_changes ||--o{ agent_suggestions : "prompts"
    agent_runs ||--o{ agent_run_steps : "logs"
    agent_runs ||--o{ agent_items : "produces"
    agent_runs ||--o{ agent_questions : "asks"

    jobs_applications {
        text id PK
        text company
        text position
        text status
        text applied_on
        text resume_id FK
    }
    jobs_resumes {
        text id PK
        text original_name
        text stored_name
        integer is_main
    }
    agent_runs {
        text id PK
        text application_id FK
        text kind
        text state
    }
    agent_items {
        text id PK
        text application_id FK
        text run_id FK
        text kind
        text state
    }
```

### Calendar, people, and checklist

```mermaid
erDiagram
    calendar_events ||--o{ email_reminders : "sends"
    calendar_events ||--o| jobs_certification_events : "marks"
    calendar_events |o--o{ agent_suggestions : "created from"
    calendar_events |o..o{ jobs_followup_suggestions : "created from"
    calendar_events |o..o| people_follow_ups : "shows"
    people ||--o{ people_contacts : "has"
    people ||--o{ people_follow_ups : "has"
    people_contacts |o--o{ people_follow_ups : "leads to"
    checklist_tasks ||--o{ checklist_task_notes : "has"

    calendar_events {
        text id PK
        text event_type
        text title
        text starts_at_utc
        text time_zone
    }
    email_reminders {
        text id PK
        text event_id FK
        text send_at_utc
        text status
    }
    people {
        text id PK
        text name
        text email
        text company
    }
    people_follow_ups {
        text id PK
        text person_id FK
        text contact_id FK
        text event_id
        text follow_up_on
    }
```

### Money

```mermaid
erDiagram
    money_bills ||..o{ money_hardship_drafts : "has letters"

    money_bills {
        text id PK
        integer amount_cents
        text due_date
        text frequency
        text lender
        text priority
    }
    money_hardship_drafts {
        text id PK
        text bill_id
        text request_kind
        text body
    }
```

### Tables with no links

| Group | Tables |
| --- | --- |
| Profile and paperwork | `profile`, `termination_files` |
| Checklist | `checklist` |
| Journals | `journal_lock`, `journals` |
| Money | `money_settings`, `money_severance`, `money_unemployment`, `money_income`, `money_spendings`, `money_documents` |
| Jobs | `jobs_activities`, `jobs_certification` |
| App | `app_settings`, `search_cache` |

`accounts.db` is shared by the whole copy and has five more, defined in [`backend/app/accounts.py`](backend/app/accounts.py): `user`, `accesstoken`, `login_failure`, `email_request`, and `existing_data`.

Deleting an application also deletes its history, runs, drafts, and saved copy. Before you delete a resume, the app lists where copies of its text remain.

## Security and cybersecurity checks

### Protections in place

| Risk | Protection | Tests |
| --- | --- | --- |
| Someone opening the app without a login | Every route except the login ones needs a session, checked on the server | `test_auth_access.py` |
| One account reaching another's data | Each account has its own database and folder, and its ID comes only from the session | `test_auth_ownership.py`, `test_auth_background.py` |
| Password guessing | Limits on failed logins, and answers that do not say whether an email has an account | `test_auth_login.py` |
| Other computers reaching the app | Both servers start only on a loopback address (this computer) | `test_bind.py`, `loopback.test.ts` |
| Other websites calling the API | Requests with an unknown `Host` or `Origin` get a 403 | `test_local_request.py` |
| Private files being committed to Git | The backend won't start if the data folder is in a Git repo and not ignored | `test_datadir.py` |
| Disguised resume files | Type, signature, and size are checked, and files get generated names | `test_resume_files.py` |
| Personal details in web searches | Queries with contact details, past employers, schools, or resume text are blocked | `test_search_guard.py` |
| Hidden instructions in job posts | Hidden text is removed, and suspicious lines need your confirmation | `test_posting_safety.py` |
| OpenAI storing responses | Requests set `store` to false | `test_openai_store.py` |
| Resume text in traces | Tracing is off for any run that uses a resume | `test_agent_tracing.py` |
| Someone reading your journals | Entries are encrypted with a key made from your password | `test_journals.py` |
| Leaked API keys or private files | Keys are read from `.env`, which Git ignores | `test_shared_files.py` |

### Known gaps

- **Only journals are encrypted.** A login protects the app, not the files on disk. Anyone who can open your Mac account can read them. Resumes, termination papers, money records, and everything else are stored as plain files. Turn on FileVault to protect the whole disk.
- **Journal encryption is custom code.** It is built from standard parts (scrypt and HMAC-SHA256) but has not been independently reviewed.
- **Journal entries can be erased without the password.** The reset option does not ask for it.
- **Link checks are partial.** A web address that redirects to, or resolves to, a private network address is not blocked.
- **Termination files are checked by extension and size only**, not by their contents.

### Run the checks

```bash
# Known vulnerabilities in Python packages
python3 -m pip install pip-audit
python3 -m pip_audit -r backend/requirements.txt

# Known vulnerabilities in the frontend: shipped packages, then everything
cd frontend
npm audit --omit=dev
npm audit
cd ..

# Should print nothing: secret or data files tracked by Git
git ls-files | grep -E '(^|/)(\.env$|data/)|\.(pem|key|db)$'
```

Results on December 29, 2026:

| Check | Result |
| --- | --- |
| Python packages the app uses | No known vulnerabilities. An older `pip` in the virtual environment has some. `.venv/bin/pip install --upgrade pip` fixes them. |
| Frontend packages that ship | No known vulnerabilities |
| Frontend development tools | 5 findings (2 critical, 2 high, 1 moderate) in the Vitest and jsdom test tools. The fixes need major version upgrades. |
| Secrets in Git | No `.env` file or recognizable API key found in the current files or history |

See [`docs/SECURITY.md`](docs/SECURITY.md) for more, including how to move data from an older version.

## Prerequisites

- macOS 12.5 or newer
- Python 3.12
- Node.js 22.12 or newer, but below 23
- Git

Docker is not needed. API keys are optional:

| Key in `.env` | Turns on |
| --- | --- |
| `OPENAI_API_KEY` | Fill from link, research, scoring, drafts, and Money help |
| `TAVILY_API_KEY` | Web search during research |
| `RESEND_API_KEY`, `RESEND_FROM_EMAIL` | Email reminders, signup confirmation, and password reset links |
| `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL` | Tracing |

Use your own keys. Nobody else's are included, and yours stay in your `.env`. OpenAI, Tavily, and Resend may charge for use.

With `RESEND_FROM_EMAIL` blank, Resend's test sender is used. It reaches only the address of your own Resend account. To email other addresses, verify a domain in Resend and use a sender on it.

## Running locally

**1. Get the code**

```bash
git clone https://github.com/sepid007/laidoff-helper.git
cd laidoff-helper
```

**2. Install**

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cd frontend && npm ci && cd ..
```

**3. Add your keys (optional)**

```bash
cp .env.example .env
```

Open `.env` and fill in the keys you want. Never commit this file.

**4. Start the backend**

```bash
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

**5. Start the frontend in a second terminal**

```bash
cd frontend
npm run dev
```

**6. Open <http://127.0.0.1:5173>**, choose **Create an account**, and save a profile with your name.

Keep ports 8000 and 5173, because the backend rejects requests from other ports. Email reminders are sent only while the backend is running.

To try the app without touching your real data, start the backend with a temporary folder:

```bash
LAIDOFF_DATA_DIR=/tmp/laidoff-demo .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

## Accounts

Run these from the repo root, on the computer where the app runs. They ask for passwords and never show them.

| Task | Command | App must be stopped? |
| --- | --- | --- |
| Reset a forgotten password | `.venv/bin/python -m backend.app.accounts_cli reset-password you@example.com` | No |
| Move data from before accounts into yours | `.venv/bin/python -m backend.app.accounts_cli assign-existing-data you@example.com` | Yes |
| Create the demo account | `.venv/bin/python -m backend.app.accounts_cli demo create` | No |
| Put the demo account back to its starting content | `.venv/bin/python -m backend.app.accounts_cli demo reset` | Yes |

The demo account is for recordings and screenshots. It has made-up data in every section, and the app never sends it email. Log in as `demo@example.com` with the password you chose. The same password opens its journals.

## Updating

Your data and `.env` are not part of the download, so updating does not change them.

1. Stop both servers.
2. Run `git pull`.
3. Repeat step 2 of [Running locally](#running-locally) to update the packages.
4. Start both servers. Each account's tables are updated when the backend starts.

If you used the app before it had accounts, the backend says that your earlier data is waiting. Create an account, stop the backend, and run `assign-existing-data`. It makes a backup, copies everything into your account, checks that every record and file matches, and leaves the original files unchanged.

## Commands

Run these from the repo root.

| Task | Command |
| --- | --- |
| Start the backend | `.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000` |
| Start the frontend | `npm --prefix frontend run dev` |
| Test the backend | `.venv/bin/python -m pytest` |
| Test the frontend | `npm --prefix frontend test` |
| Check types and build the frontend | `npm --prefix frontend run build` |

The tests use fake services, so they need no API keys and cost nothing.

## Project layout

```text
laidoff-helper/
├── backend/
│   ├── app/
│   │   ├── main.py          App startup, request checks, reminder loop
│   │   ├── accounts.py      Accounts, logins, and limits
│   │   ├── auth_guard.py    Login check for every route
│   │   ├── accounts_cli.py  Account commands
│   │   ├── db.py            Tables and all database access
│   │   ├── models.py        Request and response shapes
│   │   ├── api/             Routes, one file per area
│   │   ├── jobs_*.py        Research agent, scoring, drafts, EDD record
│   │   ├── money_*.py       Runway math and Money help
│   │   └── ...              Security checks, email, search, tracing
│   ├── tests/               pytest tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx          Page switching
│   │   ├── api.ts           Calls to the backend
│   │   ├── components/      One component per page, plus shared/
│   │   └── styles.css
│   ├── tests/               Vitest tests
│   └── vite.config.ts
├── docs/
│   ├── SECURITY.md
│   ├── design/              Design guide and reference images
│   └── screenshots/         Images used in this README
├── specs/                   Spec, plan, and tasks for each feature
└── .env.example             Template for your keys
```

## Deployment

**The app is not deployed, and it should not be hosted yet.** It stores most private data unencrypted. It also refuses to start on a public address, on purpose.

Before hosting it, the project would need at least:

1. Encryption for resumes, drafts, saved copies, and other private files.
2. HTTPS, a login cookie sent only over HTTPS, and request checks that allow the real web address.
3. A way to serve the built frontend. `npm run build` creates `frontend/dist`, but the backend does not serve it.
4. Fixes for the [known gaps](#known-gaps), a data folder that isn't Mac-specific, and backups.

The first is a project requirement, listed in [`docs/SECURITY.md`](docs/SECURITY.md).

## Continuous integration

No CI is set up, so nothing runs automatically when you push. Until it is, run these before pushing:

```bash
.venv/bin/python -m pytest
npm --prefix frontend test
npm --prefix frontend run build
```

A GitLab pipeline would run the same three commands, plus the audits from [Run the checks](#run-the-checks).
