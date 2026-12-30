# Security

LaidOff Helper is a local app. It keeps resumes, job records, and other private files on this computer.

## Accounts and login

- Every route needs a login except the login, signup, confirmation, and reset ones. The check is on the server and also covers routes added later.
- Each account has its own database and uploads folder. The account comes from the session, never from an address or request body.
- Agents, background jobs, and reminders run for one account at a time and stop if there is none.
- The fastapi-users library hashes passwords (Argon2id) and creates and checks sessions and emailed links. The app has no password code of its own, apart from the separate journal password.
- Passwords need at least 12 characters, and common ones are refused. The list of common passwords was written for this project and is shorter than a published one.
- The session is in a cookie that page scripts cannot read and other sites cannot send. It ends after 7 days without use, 30 days after login, or at logout.
- A new password ends every earlier login for that account.
- After 5 failed logins for one email, or 20 from one computer, within 15 minutes, more tries are refused for 15 minutes.
- Login, reset, and email signup answer the same way whether or not an email has an account. **Without email set up, signup does say that an address could not be used.**
- Anyone who can use this computer's user account can run the reset command, and can read the data files directly.

### What a login does not protect

- Files on disk are not encrypted, except journal entries. Turn on FileVault.
- Browsers share cookies between ports on the same address. Another program serving pages from `127.0.0.1` on this computer could receive the session cookie. Run only programs you trust.

## Local protections

- The app starts only on a loopback address.
- Requests are accepted only when the Host and Origin are this app's own local address.
- OpenAI requests set `store` to false.
- Langfuse tracing stays off for any run that uses a resume.
- Resume uploads are limited to readable file types, checked by signature and size, and stored under generated names.
- Search queries are checked before they are sent to the search provider. A blocked query is logged with the private part replaced by `[removed]`.
- Jobs web research uses Tavily basic search. `TAVILY_API_KEY` stays in the local `.env` and is never logged or shown.
- Search results are cached on this computer for 7 days. The run log shows the credits used.
- By default, app data lives outside the repository, in `~/Library/Application Support/LaidOff Helper`. New folders there can be opened only by your user on this computer.
- The app refuses to start if the data folder is inside a Git repository and is not ignored.

## Moving data from before accounts

When the backend starts, it says if earlier data is waiting. No account can see that data until you assign it.

1. Create an account in the app.
2. Stop the app.
3. Run:

   ```sh
   .venv/bin/python -m backend.app.accounts_cli assign-existing-data you@example.com
   ```

The command makes a backup, copies everything, and checks that every record and file matches. The original files are not changed. Your journal password stays the same. If it stops partway, run it again.

## Moving data out of the repository folder

Much older data may still be in the repository folder `data/`. The app does not move it.

1. Stop the app.
2. Create the new folder:

   ```sh
   mkdir -p "$HOME/Library/Application Support/LaidOff Helper"
   ```

3. Copy the current data:

   ```sh
   cp -R "data/." "$HOME/Library/Application Support/LaidOff Helper/"
   ```

4. Start the app again and confirm the records are there.
5. Only after that, the old `data/` folder may be deleted.

To keep using the old folder for now, start with `LAIDOFF_DATA_DIR` set to that folder. It must stay ignored by Git.

## Required before hosting

Do not host this app, or make it reachable from another computer, until stored resumes, extracted resume text, drafts, Applied copies, and other private files are encrypted. A login alone is not enough.

Hosting also needs HTTPS and a session cookie that is sent only over HTTPS. Neither is part of the current local app.
