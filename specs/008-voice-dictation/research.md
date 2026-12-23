# Research: Voice Dictation

## Speech recognition

- **Decision**: Use the browser Web Speech API. Prefer `SpeechRecognition`, and fall back to `webkitSpeechRecognition`. Recognize English (US). Do not add a library or a paid service.
- **Rationale**: The user required the browser API, the webkit prefix fallback, and no new dependency. Safari 14.1 and later, including Safari 15.6 on macOS 12.5, provide the prefixed API.
- **Alternatives considered**: A paid speech service, and a new speech library. Both were rejected.

## On-device recognition first

- **Decision**: When the browser supports on-device recognition and English (US) is available on the device, use on-device recognition. If the language pack can be installed, install it and then use on-device recognition.
- **Rationale**: The user asked to use on-device recognition when available. On-device recognition keeps audio on the device.
- **Alternatives considered**: Always using the browser's online recognition. That would send audio off the device even when on-device recognition is available.

## Online fallback

- **Decision**: If on-device recognition is not available, do not start online recognition until the user agrees. Ask before that fallback, and explain that the browser may send audio to an outside service. If the user declines, listening does not start.
- **Rationale**: The user asked to be asked before falling back to the online service. The feature spec also requires a notice before first use.
- **Alternatives considered**: Falling back automatically after a general notice. That would start online recognition without a specific fallback choice.

## Reusable dictation control

- **Decision**: Build one reusable dictation control and use it on the Journals text box.
- **Rationale**: The user asked for one reusable component. Other text boxes can use it later.
- **Alternatives considered**: Writing dictation only inside Journals, which would not be reusable.

## Insertion and listening

- **Decision**: Insert finalized and in-progress words at the cursor. Keep the text that was already in the box, and keep words already accepted from the current dictation. Continue listening through short pauses by starting recognition again if the browser stops while the user still wants to dictate. Stop when the user clicks the microphone again, switches sections, or leaves the page.
- **Rationale**: Words should appear while speaking, existing text must remain, and short pauses must not end dictation.
- **Alternatives considered**: Replacing the whole text box with the latest transcript, which would delete existing text.

## Audio storage

- **Decision**: Do not record or store audio in the app. The browser handles recognition.
- **Rationale**: The spec forbids recording or storing audio in the app.
- **Alternatives considered**: Saving audio with the journal, which the spec forbids.

## Unsupported browsers

- **Decision**: Hide the microphone button when neither `SpeechRecognition` nor `webkitSpeechRecognition` exists.
- **Rationale**: The spec requires hiding the button when the browser does not support speech recognition.
- **Alternatives considered**: Showing a disabled button, which the spec does not ask for.
