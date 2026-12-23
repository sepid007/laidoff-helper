# Data Model: Daily Journal Entries

## Journal Entry

One entry belongs to one local calendar day.

| Field | Meaning |
| --- | --- |
| entry_date | The local calendar date of the entry, `YYYY-MM-DD`. Unique. |
| body | The text written for that day. Stored encrypted. |
| word_count | Number of words in the entry. |
| updated_at | When the entry was last saved. |

## Validation

- `entry_date` must be a real calendar date.
- A new or updated entry cannot be later than the user's local today.
- An entry can have up to 1,000 words.
- Empty or whitespace-only text deletes that day's entry.
- Existing entries keep their stored dates.
- If an existing entry has no valid date, it is kept and assigned to the local date of its last save.

## State

- **Locked**: Saved journal text is hidden until the journal password unlocks it.
- **Open day**: Journals shows one entry for the selected date.
- **Saved**: The latest writing for that date is stored.
- **Deleted**: That date no longer has an entry.
