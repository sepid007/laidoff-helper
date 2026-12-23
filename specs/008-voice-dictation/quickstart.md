# Quickstart: Voice Dictation

## Prerequisites

- Local backend on `http://127.0.0.1:8000`
- Local frontend on `http://127.0.0.1:5173`
- A saved profile with a name
- Journals unlocked with the journal password
- A browser that supports speech recognition, and microphone access

## Run

Start the existing backend and frontend the same way as before. No new dependencies are required.

## Validate

1. Open Journals. Confirm the microphone button is inside the journal text box, at the bottom right.
2. Start dictation. If on-device recognition is unavailable, confirm the app asks before using the online service, and that listening does not start until the user agrees.
3. Speak a short sentence into a journal that already has text. Confirm the words appear while speaking, are inserted at the cursor, and do not replace the existing text.
4. Pause briefly. Confirm listening continues. Click the microphone again and confirm listening stops.
5. Edit the dictated text and click Save journal. Confirm the edited text is saved.
6. Start dictation, switch to another section, and confirm listening has stopped.
7. Confirm a clear message appears if microphone access is denied.
8. In a browser without speech recognition, confirm the microphone button is hidden.

## Automated tests

Run the frontend tests with Vitest.
