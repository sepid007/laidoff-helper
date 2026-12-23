# Data Model: Journal Sidebar Navigation

Existing profile, termination-file, and checklist records stay unchanged.

## Journal

One journal for one calendar day. Stored in `journals`.

| Field | Type | Rules |
| --- | --- | --- |
| entry_date | text | Required. Calendar date `YYYY-MM-DD`. Unique |
| ciphertext | text | Required. Encrypted journal text |
| nonce | text | Required. Used with the encrypted journal text |
| tag | text | Required. Authenticates the encrypted journal text |
| word_count | integer | Required. From 1 through 1,000 |
| updated_at | datetime text | UTC timestamp of the latest saved change |

## Journal Lock

| Field | Type | Rules |
| --- | --- | --- |
| salt | text | Required. Random salt for deriving the journal key |
| verifier | text | Required. Confirms the journal password without storing the password |
| updated_at | datetime text | UTC timestamp when the journal password was set |

## Validation rules

- A journal day has at most one journal.
- A journal has at most 1,000 words.
- A blank journal is not saved.
- Saved journal text is stored encrypted.
- The journal password is not stored.
- Existing profile, file, and checklist records remain.
