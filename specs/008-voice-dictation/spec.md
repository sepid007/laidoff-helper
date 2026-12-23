# Feature Specification: Voice Dictation

**Feature Branch**: `008-voice-dictation`

**Created**: 2026-12-23

**Status**: Draft

**Input**: User description: "Voice dictation for text boxes, starting with Journals.

- A microphone button sits inside the text box on the button right corner. Click to start, click
  again to stop.
- My words appear as I speak, inserted at the cursor. Never replace or
  delete text that is already there.
- Keep listening through short pauses until I stop it.
- Show clearly when it is listening. Style it per docs/design/DESIGN.md.
- I can edit the text afterward, and it saves like typed text.
- Stop listening if I switch sections or leave the page.
- Show a clear message if microphone access is denied, the connection
  fails or no speech is heard.
- Hide the button if the browser doesn't support speech recognition.
- Language: English (US).
- Don't record or store audio in the app.
- Before first use, tell me that the browser may send audio to an outside service."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Dictate into a journal (Priority: P1)

The user opens Journals and dictates into the journal text box. A microphone button sits inside the text box, in the bottom right corner. The first click starts listening. The next click stops it. Spoken words appear as the user speaks and are inserted at the cursor. Text already in the box is never replaced or deleted by dictation. Listening continues through short pauses until the user stops it. The language is English (US). The user can edit the dictated text afterward, and it saves the same way typed text saves.

**Why this priority**: Dictation lets the user write a journal by speaking, which is the purpose of this feature.

**Independent Test**: Open Journals, dictate a short sentence into a journal that already has text, stop dictation, edit the result, and save. The earlier text is still there, the spoken words were added at the cursor, and the saved entry matches the edited text.

**Acceptance Scenarios**:

1. **Given** Journals is unlocked and the browser supports speech recognition, **When** the user opens the journal text box, **Then** a microphone button is shown inside the text box, in the bottom right corner.
2. **Given** the microphone button is visible, **When** the user clicks it, **Then** dictation starts.
3. **Given** dictation is listening, **When** the user clicks the microphone button again, **Then** dictation stops.
4. **Given** dictation is listening, **When** the user speaks English, **Then** the spoken words appear as the user speaks and are inserted at the cursor.
5. **Given** the journal text box already contains text, **When** the user dictates, **Then** the existing text is not replaced or deleted.
6. **Given** dictation is listening, **When** the user pauses briefly, **Then** listening continues until the user stops it.
7. **Given** dictated text is in the journal, **When** the user edits it and saves the journal, **Then** the edited text is saved the same way typed text is saved.

---

### User Story 2 - See when listening is happening (Priority: P1)

The user can tell when dictation is listening. The microphone button and the listening state follow the visual direction in `docs/design/DESIGN.md`.

**Why this priority**: The user needs a clear signal that the microphone is on.

**Independent Test**: Start dictation and confirm the listening state is visible. Stop dictation and confirm the listening state ends.

**Acceptance Scenarios**:

1. **Given** dictation is not listening, **When** the user looks at the journal text box, **Then** the microphone button does not show the listening state.
2. **Given** the user starts dictation, **When** listening begins, **Then** the listening state is clearly shown.
3. **Given** dictation is listening, **When** the user stops it, **Then** the listening state is no longer shown.
4. **Given** the microphone button and listening state, **When** the user views Journals, **Then** their appearance follows `docs/design/DESIGN.md`, meets readable contrast, and remains usable at 375px and 1440px.

---

### User Story 3 - Stop safely and handle problems (Priority: P1)

Dictation stops if the user switches sections or leaves the page. If the browser does not support speech recognition, the microphone button is hidden. Before the first use, the user is told that the browser may send audio to an outside service. Clear messages appear if microphone access is denied, the connection fails, or no speech is heard. The app does not record or store audio.

**Why this priority**: The user needs to know what happens to audio, and dictation must not keep listening after the user has moved on.

**Independent Test**: Start dictation, switch to another section, and confirm listening has stopped. Try each failure message. Confirm the first-use notice appears before the first dictation.

**Acceptance Scenarios**:

1. **Given** dictation is listening, **When** the user switches to another section, **Then** dictation stops.
2. **Given** dictation is listening, **When** the user leaves the page, **Then** dictation stops.
3. **Given** the browser does not support speech recognition, **When** the user opens Journals, **Then** the microphone button is not shown.
4. **Given** the user has not used dictation before, **When** the user starts dictation for the first time, **Then** the user is told that the browser may send audio to an outside service before listening begins.
5. **Given** microphone access is denied, **When** the user tries to dictate, **Then** a clear message says microphone access was denied.
6. **Given** the speech connection fails, **When** the user tries to dictate, **Then** a clear message says the connection failed.
7. **Given** dictation is listening and no speech is heard, **When** that happens, **Then** a clear message says no speech was heard.
8. **Given** the user dictates, **When** dictation ends, **Then** the app has not recorded or stored the audio.

---

### Edge Cases

- What happens when the cursor is in the middle of existing text? Spoken words are inserted at the cursor, and the text before and after the cursor stays.
- What happens when dictation would go over the journal word limit? Existing journal limits still apply, and extra words are not saved.
- What happens when the user switches journal dates while dictating? Dictation stops, and text already inserted stays in the entry where it was spoken.
- What happens when the user locks Journals while dictating? Dictation stops.
- What happens when the first-use notice is declined? Listening does not start, and the journal text stays as it was.
- What happens when speech recognition is supported but the microphone is unavailable? A clear message is shown, and existing text stays unchanged.
- What happens on a later dictation after the first-use notice was accepted? The notice is not required again before listening starts.
- What happens when the user types while dictation is not listening? The microphone button does not change typed text.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The journal text box MUST show a microphone button inside the text box, in the bottom right corner, when the browser supports speech recognition.
- **FR-002**: Clicking the microphone button MUST start dictation. Clicking it again MUST stop dictation.
- **FR-003**: Spoken words MUST appear as the user speaks and MUST be inserted at the cursor.
- **FR-004**: Dictation MUST NOT replace or delete text that is already in the text box.
- **FR-005**: Dictation MUST keep listening through short pauses until the user stops it.
- **FR-006**: The listening state MUST be clearly shown while dictation is listening.
- **FR-007**: The microphone button and listening state MUST follow `docs/design/DESIGN.md`.
- **FR-008**: Users MUST be able to edit dictated text afterward, and dictated text MUST save the same way typed text saves.
- **FR-009**: Dictation MUST stop if the user switches sections or leaves the page.
- **FR-010**: A clear message MUST be shown if microphone access is denied.
- **FR-011**: A clear message MUST be shown if the speech connection fails.
- **FR-012**: A clear message MUST be shown if no speech is heard.
- **FR-013**: The microphone button MUST be hidden if the browser does not support speech recognition.
- **FR-014**: Dictation MUST use English (US).
- **FR-015**: The app MUST NOT record or store audio.
- **FR-016**: Before the first use of dictation, the user MUST be told that the browser may send audio to an outside service, and listening MUST NOT start until the user continues.
- **FR-017**: This feature starts with the Journals text box. Other text boxes are outside this feature.
- **FR-018**: Existing journal rules, including the journal password, the daily word limit, and saving with Save journal, MUST remain.

### Key Entities

- **Dictation Session**: One period of listening, started and stopped by the microphone button. It inserts English (US) speech into the journal text box and does not keep the audio.
- **Journal Entry**: The user's private writing for one local calendar day. Dictated text becomes part of the entry only when the journal is saved.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of dictated sessions insert spoken words at the cursor without replacing or deleting text that was already in the journal.
- **SC-002**: 100% of attempts to switch sections or leave the page while dictating stop listening.
- **SC-003**: A user can start dictation, speak a short sentence, stop, and save the journal in under 1 minute when microphone access is allowed.
- **SC-004**: 100% of denied-microphone, failed-connection, and no-speech cases show a clear message.
- **SC-005**: 100% of first dictation attempts show the outside-service notice before listening begins.
- **SC-006**: No audio from dictation is stored by the app.

## Assumptions

- "Button right corner" means the bottom right corner of the text box.
- This feature adds dictation to the Journals text box first. Other text boxes can be covered later.
- The first-use notice is shown once. After the user continues, later dictation does not ask again on that browser.
- If the user does not continue from the first-use notice, listening does not start.
- Short pauses mean ordinary pauses in speech, not a request to stop listening.
- Existing journal behavior remains, including password protection, the 1,000-word limit, and saving only when Save journal is clicked.
- Each nav link shows only its own section.
- The supported page still works at 375px and 1440px, with readable contrast.
