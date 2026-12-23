# UI Contract: Voice Dictation

Dictation starts on the Journals text box. Each nav link shows only its own section. Journal saving still uses Save journal.

## Microphone button

- Shown inside the journal text box, in the bottom right corner, when the browser supports speech recognition.
- Hidden when the browser does not support speech recognition.
- First click starts dictation. Second click stops it.
- Listening is clearly shown.
- The button and listening state follow `docs/design/DESIGN.md`.

## Dictation

- English (US).
- Spoken words appear as the user speaks and are inserted at the cursor.
- Existing text is not replaced or deleted.
- Short pauses do not stop listening.
- Dictated text can be edited and is saved like typed text.

## Recognition choice

- On-device recognition is used when it is available.
- If on-device recognition is not available, the user is asked before the browser uses the online service.
- The question explains that the browser may send audio to an outside service.
- Listening does not start if the user declines.

## Stopping and messages

- Dictation stops when the user switches sections or leaves the page.
- A clear message is shown if microphone access is denied, the connection fails, or no speech is heard.
- The app does not record or store audio.
