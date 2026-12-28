# Security

LaidOff Helper is a local app. It keeps resumes, job records, and other private files on this computer.

## Local protections

- The app starts only on a loopback address.
- Requests are accepted only when the Host and Origin are this app's own local address.
- OpenAI requests set `store` to false.
- Langfuse tracing stays off for any run that uses a resume.
- Resume uploads are limited to readable file types, checked by signature and size, and stored under generated names.
- Search queries are checked before they are sent to the search provider. A blocked query is logged with the private part replaced by `[removed]`.
- Jobs web research uses Tavily basic search. `TAVILY_API_KEY` stays in the local `.env` and is never logged or shown.
- Search results are cached on this computer for 7 days. The run log shows the credits used.
- By default, app data lives outside the repository, in `~/Library/Application Support/LaidOff Helper`.
- The app refuses to start if the data folder is inside a Git repository and is not ignored.

## Moving existing data

Existing data may still be in the repository folder `data/`. The app does not move it.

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

Do not host this app, or make it reachable from another computer, until both of these are in place:

- Encryption for stored resumes, extracted resume text, drafts, Applied copies, and other private files.
- A login, so only the owner can open the app and its data.

These are required before hosting. They are not part of the current local app.
