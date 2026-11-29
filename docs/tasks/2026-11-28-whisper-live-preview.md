# Task: Keep Earlier Text in Whisper Previews and Clean Up Chinese Transcripts

Status: Implementation and local verification are complete.

## Goals and Acceptance

- [x] Show the preview before the key is released when audio is played at recording speed. Keep earlier text readable after the old eight-second limit and wrap text in narrow terminals.
- [x] End common, clear questions with a question mark. Fix obvious breaks and preserve negation, numbers, filenames, and quoted text.
- [x] Remove standalone fillers from the preview and full transcript. Preserve meaningful phrases such as "This is the restriction."
- [x] Show no text for silence. If the preview fails, transcribe the full recording when the key is released.

## Plan and Approval

- [x] Review the current Whisper implementation and Windows workflow. Reproduce the delay and the loss of earlier text.
- [x] Use the existing local Whisper cache to decode shorter previews, keep confirmed earlier text, and share Chinese transcript cleanup.
- [x] Test the preview at normal playback speed, terminal wrapping, and full transcription. Run and update inline checks and documentation.

## Verification and Handoff

| Command or manual check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| Transcribe two seconds of speech before the change and check a long recording's preview snapshot | Windows, existing Whisper INT8 on CPU | The first inference took about 9.4 seconds. The long recording snapshot used only the last eight seconds. |
| Play 20.71 seconds of synthetic Mandarin with trailing silence at normal speed | Project `.venv`, offline model, interactive PowerShell set to 38 columns | The first preview appeared after about 3.43 seconds. The last preview used four lines and kept the beginning and end. A separate silence check returned empty text. |
| Use 41.4 seconds of joined audio to exercise the long recording preview path directly | Local Whisper INT8 on CPU | Finished in about 18.0 seconds and retained both occurrences of "first item" and "final result." |
| Run the full transcription function used after key release | Same synthetic speech | The transcript read, in English translation, "First, write the record to the terminal. Second, do not change the configuration, only add one option. Third, show the list first. Can I view the final result in the terminal?" |
| Both inline Windows workflow checks, `compileall`, `pip check`, `--check`, and `git diff --check` | Project `.venv` | Passed. Covered PCM audio, narrow terminals, empty and failed previews, question marks, quotes, negation, and filenames. |

- See the [development guide](../DEVELOPMENT.md) for the commands and the [architecture](../ARCHITECTURE.md) for the process.
- The end of the preview sometimes repeated or misrecognized words. In the sample, a filler like "I mean" before "third item" remained in the preview. The full transcript removed it. This test used synthetic speech and a real PowerShell session. Speech through the microphone, how key presses feel in VS Code, accuracy on natural speech, and a paid DeepSeek request still need verification.
