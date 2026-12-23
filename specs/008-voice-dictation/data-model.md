# Data Model: Voice Dictation

Voice dictation does not add stored journal fields. Journal entries stay as they are. Dictated text is saved only when the journal is saved.

## Dictation Session

One period of listening for one text box.

| Field | Meaning |
| --- | --- |
| listening | Whether dictation is currently listening. |
| language | English (US). |
| recognition_mode | On-device when available. Online only after the user agrees to the fallback. |
| insertion_point | The cursor position where spoken words are inserted. |
| existing_text | Text that was already in the box before the spoken words were inserted. |

## Validation

- Existing text is not replaced or deleted by dictation.
- Spoken words are inserted at the insertion point.
- Audio is not stored by the app.
- The journal word limit still applies when the journal is saved.

## State

- **Idle**: The microphone button is visible and dictation is not listening.
- **Awaiting fallback choice**: On-device recognition is unavailable, and listening has not started.
- **Listening**: Spoken words appear and are inserted at the cursor.
- **Stopped**: Listening has ended because the user stopped it, switched sections, or left the page.
- **Unsupported**: The browser has no speech recognition, and the microphone button is hidden.
