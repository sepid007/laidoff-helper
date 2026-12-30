# Quickstart: Checking Accounts and Login

Details are in [contracts/api.md](./contracts/api.md), [contracts/commands.md](./contracts/commands.md), [contracts/ui.md](./contracts/ui.md), and [data-model.md](./data-model.md).

## Before you start

Use a temporary data folder so your real data is not touched.

```sh
.venv/bin/pip install -r backend/requirements.txt
export LAIDOFF_DATA_DIR=/tmp/dorood-check
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In a second terminal: `npm --prefix frontend run dev`

## Automated tests

```sh
.venv/bin/python -m pytest
npm --prefix frontend test
npm --prefix frontend run build
```

Tests use a temporary folder, a fake mailbox, and fake AI and search. They use no credits and send no email.

| File | Proves | Requirements |
| --- | --- | --- |
| `test_auth_access.py` | Every route the app has, read from the app itself, rejects a signed-out request unless it is on the open list | FR-008, 009, 033 |
| `test_auth_ownership.py` | User A cannot open, edit, delete, link to, list, or export user B's records and files, for every record type. B's data is identical afterwards | FR-010 to 014, 032 |
| `test_auth_login.py` | Signup, login, logout, sessions, password rules, same messages, timing, and limits, with email on and off | FR-001 to 007, 018 to 024 |
| `test_auth_background.py` | Research, drafting, reuse, reminders, tracing masks, and jobs with no user | FR-015 to 017 |
| `test_existing_data.py` | Assignment, backup, matching counts, interruption at each step, a second run, and the journal password | FR-025 to 027 |
| `test_demo_account.py` | Create, content in every section, reset, and no email | FR-028, 029 |
| `test_shared_files.py` | No key, data file, or private setting is tracked by Git, and no code holds a fallback key | FR-035, 038, 039 |
| `auth.test.tsx` | The four pages, redirects, return address, expiry message, and Log out | FR-008, 030, 031 |

The two `test_datadir.py` tests and the calendar holiday test that failed during this feature now pass.

| Run | Backend | Frontend | Build |
| --- | --- | --- | --- |
| Before this feature (T001) | 314 passed, 2 failed | 159 passed, 1 failed | Passes |
| After this feature (T071) | 461 passed, 2 failed | 197 passed, 1 failed | Passes |
| After the test fixes | 463 passed | 198 passed | Passes |

The data-folder ignore check treats `data/` as ignored even when that folder is not present. The holiday test opens the week that contains Christmas Day.

## Check by hand

1. **Signed out**: open `http://127.0.0.1:5173/#money`. You see login, never the Money page.
2. **Sign up**: create an account. You are signed in, and every section is empty.
3. **Two people**: in a private window, create a second account. Copy a file link and a job from the first account and open them in the second. Both say not found.
4. **Log out**: press **Log out**, then Back. No private page appears.
5. **Limit**: fail five logins with a made-up address, then try again. The sixth is refused. It is the same for a real address.
6. **Reset**: run the reset command, then log in with the new password. The old one fails, and the other window is signed out.
7. **Existing data**: stop the app. Copy your real `laidoff.db` and `uploads` into the temporary folder, sign up, stop the app again, and run `assign-existing-data`. Everything appears, and your journal password still works.
8. **Demo**: run `demo create`, log in, and open all eight sections. Change something, run `demo reset`, and check it is back.
9. **Size**: check login at 375px and 1440px.
10. **No keys**: start with an empty `.env`. Everything except AI, web research, and email works, and those say which key is missing.
11. **Fresh download**: clone into a new folder and follow only the README. Login should be running in under 15 minutes.

## Before real use

Do steps 1 to 9 first. Then run `assign-existing-data` on your real data folder. The original files are left unchanged.
