# Task: Limit Transcript Languages and Improve Commas

Status: Implementation and local verification are complete.

## Goals and Acceptance

- [x] Select only Mandarin or English when decoding the preview and full recording. Convert Traditional Chinese to Simplified Chinese, keep English words, and filter out Cyrillic, kana, and Korean characters.
- [x] Remove incorrect commas between prepositions and their objects, and between verbs and their objects. Keep commas in clear clause boundaries and conditional sentences.
- [x] Keep `1,024`, `app.py`, quoted text, and negation. Return an empty result for segments without valid words.

## Plan and Approval

- [x] Use mixed scripts and word timestamps to reproduce misplaced commas and unexpected foreign characters.
- [x] Use Windows system ICU to normalize Chinese characters, limit the languages already supported by Whisper decoding, and tighten the clause rules.
- [x] Run inline workflow checks, local Whisper playback, and final transcription. Review the docs.

## Verification and Handoff

| Command or manual check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| Reproduce a misplaced comma using text and word timestamps | Original local implementation | A pause between "write to" and "the log" added a comma in the full transcript. Previews could contain Traditional Chinese and Cyrillic. |
| Run both inline checks in the Windows workflow | Project `.venv`, Windows ICU | Passed. The checks covered language selection, conversion to Simplified Chinese, filtering Cyrillic and other scripts, quotes, numbers, and commas. |
| Play a 16.5-second Mandarin sample with English words at normal speed | Cached Whisper INT8, interactive PowerShell, 50 columns | The preview grew to three lines and kept "write to the log file," `PowerShell`, and a comma in a conditional sentence. The final transcript confused the Mandarin word for "inside" with a character meaning "example." |
| Run the local model on synthetic speech in English and on silence | Cached Whisper INT8, offline run | The English sample kept `Python` and `Windows`. Silence returned empty text. |
| `compileall`, `pip check`, `--check`, `git diff --check` | Project `.venv` | Passed. |

- Follow the [development guide](../DEVELOPMENT.md) to run the app and read the example aloud. See the [architecture](../ARCHITECTURE.md) for the model and data boundaries.
- Russian character filtering was checked using text and simulated language detection. Real Russian audio, speech through the microphone, and a paid DeepSeek request still need verification. Press E to correct misrecognized words.
