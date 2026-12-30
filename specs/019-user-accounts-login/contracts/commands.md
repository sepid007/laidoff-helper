# Command Contract: Accounts

Run from the project folder. All commands use the same data folder as the app, including `LAIDOFF_DATA_DIR`.

```sh
.venv/bin/python -m backend.app.accounts_cli <command>
```

| Command | What it does |
| --- | --- |
| `reset-password EMAIL` | Asks for a new password twice, without showing it. Ends every session for the account and clears its login limit |
| `assign-existing-data EMAIL` | Moves the data from before accounts into that account |
| `assign-existing-data EMAIL --replace` | The same, for an account that already has data. Backs up that account first |
| `demo create` | Asks for a password twice, then creates and fills the demo account |
| `demo reset` | Asks for the demo password, then restores the starting content |

## Rules

- Exit code `0` means it finished. `1` means it stopped, with a one-line reason and nothing half-changed.
- Passwords are never accepted as part of the command, because they would stay in the shell history. They are never printed or logged.
- `assign-existing-data` and `demo reset` refuse to run while the app is running, and say to stop it first.

## `assign-existing-data`

Create the account in the app first. On success it prints:

```text
Backup saved: <path>
Checked: 37 tables, <n> records, <n> files. All match.
Your existing data now belongs to <email>.
The original files were not changed. After you check your account, you may delete:
  <data folder>/laidoff.db
  <data folder>/uploads
```

It stops when:

| Case | Message |
| --- | --- |
| No such account | `No account uses that email. Sign up in Dorood first.` |
| Already assigned | `The existing data was already assigned on <date>.` |
| Nothing to assign | `There is no data from before accounts.` |
| The account has data | `That account already has data. Add --replace to back it up and replace it.` |
| A count or file does not match | `The copy did not match, so nothing was moved. Your data is unchanged.` |

## Startup message

When data from before accounts is still unassigned, the window running the app shows this once each time it starts:

```text
Data from before accounts is waiting and no account can see it.
Sign up in Dorood, stop the app, then run:
  .venv/bin/python -m backend.app.accounts_cli assign-existing-data YOUR_EMAIL
```
