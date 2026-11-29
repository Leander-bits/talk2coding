# Project Goals and Constraints

Updated 2026-11-28. The first CLI version supports push-to-talk recording, local Whisper transcription, and DeepSeek requests. See [DEVELOPMENT.md](DEVELOPMENT.md) for hardware, model, and paid API verification.

## Confirmed Facts

- The project is named **talk2coding**. It turns spoken development requests into prompts that a coding AI can use.
- The target users are developers and people doing vibe coding. Personal use comes first.
- Spoken requests can be wordy, repetitive, hard to follow, or unclear. The app needs to understand them, extract the important details, put them in order, and summarize them.
- The app runs in the VS Code PowerShell terminal on Windows. Users copy the generated prompt from the terminal into the Codex panel.
- The first version must define the architecture, choose an open-source speech recognition model, and use a game-style push-to-talk key. Audio capture starts when the user holds the key.
- The user sees a live local preview while holding the recording key, then the full transcript of that segment on release. They can add more segments and press Enter in the terminal to generate a single prompt.
- DeepSeek's DeepSeek-V4.1-Flash service organizes the text. Its API model ID is `deepseek-flash`. [DeepSeek docs](https://api-docs.deepseek.com/quick_start)
- The first version is a single-file Python CLI. It uses `sounddevice` to record and `faster-whisper` to transcribe. The OpenAI Python SDK sends requests to the configured DeepSeek HTTPS API base URL.

## First-Version Scope

The [setup guide](DEVELOPMENT.md#first-time-setup) covers cloning, recording, and prompt generation. [DEVELOPMENT.md](DEVELOPMENT.md) records verification.

1. At startup, check the selected microphone and load the local ASR model. Show the recording key and controls, then wait for input. Read the DeepSeek configuration when the user submits a transcript.
2. Start audio capture when the user holds the configurable key. Show the recording notice and a growing preview that wraps across lines. When the user releases the key, stop capture and transcribe the full recording.
3. E replaces the latest segment of the current draft. Enter submits the full draft. R resends the latest submitted transcript. C clears the draft and the saved submission.
4. Local ASR uses Whisper large-v3-turbo with faster-whisper. The preview and full transcript use Simplified Chinese and English terms. Clean up clearly misplaced commas, sentence endings, and standalone fillers. Preserve negatives, numbers, and technical terms.
5. DeepSeek receives the selected transcript and fixed editing instructions. It removes filler, combines repeated points, and puts the request in order while preserving goals, constraints, negatives, and explicit corrections.
6. Output a Chinese Markdown prompt with three level-one headings in order for Goal, Background, and Requirements. Put constraints under the relevant requirement. Mark unclear points or missing key facts as needing confirmation and say what to confirm.
7. Show terminal status messages in English and keep them separate from the prompt. Use start and end markers around the final output so users can copy the Markdown. Users can start a new session after finishing.

Out of scope for the first version are a VS Code extension, a graphical interface, automatic control of Codex, automatic commits, running generated commands, reading the repository automatically for context, wake words, background recording, cloud ASR, an account system, a database, and cross-device sync. The first version can rely on manual copying.

## Proposed Constraints and Data Boundaries

| Topic | Proposal and status |
| --- | --- |
| Implementation | Single-file Python 3.13 CLI on Windows x64, using a project virtual environment |
| Recording control | Poll the global recording key while the program runs. Receive session commands only from the terminal |
| Idle and stop behavior | Keep the microphone idle while waiting, processing the full recording after release, or generating a prompt. Stop capture on key release, cancellation, error, or exit |
| Data flow | Capture and transcribe audio locally. Enter sends the draft and R sends the latest submission, each with the fixed editing instructions |
| Retention | Keep the current audio, draft, and latest submission in memory. C clears the draft and latest submission. Exit releases memory. The terminal may retain scrollback. The model cache is managed separately |
| Credentials | Use secure local configuration such as environment variables. Keep credentials out of the repository, logs, and conversation |
| External calls | Live calls require separate approval for the target, request count or budget, and allowed text |
| Performance | Measure local loading, transcription, and generation before setting targets. Use official benchmarks as reference only |

## Acceptance Criteria

These criteria apply to the first version. Current Whisper checks are in the [language and comma task](tasks/2026-11-28-whisper-language.md) and [growing preview and cleanup task](tasks/2026-11-28-whisper-live-preview.md). Earlier records cover [shortcuts, punctuation, and prompts](tasks/2026-11-22-punctuation-and-repeat.md), [live transcription](tasks/2026-11-22-live-transcript.md), [recording and DeepSeek](tasks/2026-11-22-record-and-generate.md), and the [skeleton acceptance audit](tasks/2026-11-22-scaffold-acceptance-audit.md#criterion-by-criterion-review).

| ID | Scenario and check | Pass criteria |
| --- | --- | --- |
| A1 | Read the architecture and model decision records | Find the entry point, module roles, dependency direction, recording states, data boundaries, failure handling, model rationale, and alternatives. The docs clearly label proposals and current behavior |
| A2 | Start in VS Code PowerShell and leave it idle for 30 seconds with sound playing nearby | The capture stream stays closed. The session buffer receives no audio frames. No transcription job or model API request starts |
| A3 | Hold and release the recording key 10 times, including key-repeat events and speech longer than 8 seconds that wraps across lines | A growing preview appears before release. The beginning stays visible or can be found in scrollback. Each press starts one segment, release stops capture, and the full transcript includes the beginning and end |
| A4 | Move focus between the terminal, editor, and Codex panel while pressing and releasing the key | The recording key works in a normal desktop session. A focus change does not hide the release. Enter and other terminal commands do not fire from other panels. The app works without admin rights and leaves VS Code shortcuts alone |
| A5 | Test the microphone list, a chosen input, and the default input | The app uses the chosen device. Missing devices, permission denial, unsupported sample rates, and interruptions produce messages the user can act on and release resources |
| A6 | Test a short press, pure silence, noise, and a recording past the limit | Empty or unusable segments stay out of generation. At the proposed 120-second limit, the app stops and tells the user to add another segment, so a recording cannot be cut short silently. The user can retry a bad segment |
| A7 | Test ASR on at least 10 samples from the user, with their consent | Cover Mandarin, English technical terms, numbers, negatives, spoken corrections, and noise. Mark key facts first. The proposed baseline is that at least 90% of samples retain every key fact without edits. Record each error and allow edits before submission. The target is a draft and still needs a measured baseline |
| A8 | Record two segments, fix the last one, press Enter, then press R | Enter sends only the two current segments. R sends only the same latest submission and keeps any new draft. Holding R sends once. C clears the draft and latest submission |
| A9 | Check cleanup with fixed transcripts | Cover filler, repetition, explicit corrections, conflicting details, and missing information. Keep clear facts and constraints. Keep additions within the requested scope and stack. Mark unresolved conflicts for confirmation |
| A10 | View the output and copy it into Codex | The headings have the required levels and order. The Chinese is readable. The prompt body contains no logs or reasoning and can be copied by hand |
| A11 | Simulate missing keys, auth failures, rate limits, timeouts, empty results, and cut-off output | Report failure clearly. Keep the selected model and preserve the transcript for editing or manual retry. At most one request is in flight per submission, with no endless retries |
| A12 | Simulate buffer overflow, input while busy, cancellation, Ctrl+C, and abnormal exit | Show overflow and allow re-recording. Input while busy does not trigger later recording or requests. On exit, stop capture and key polling and clear session data as specified |
| A13 | Check network, files, and logs before and after integration testing | Audio stays local and is not saved by default. Only the selected transcript and fixed instructions are sent. Logs contain no secrets, full recordings, or automatically saved full transcripts |
| A14 | After model warm-up, time the same 10-, 30-, and 60-second recordings | Record the model and weights, inference device, precision, timing, and peak RAM or VRAM. The proposed GPU target is transcription no slower than the recording duration. Confirm the baseline before setting a formal target |

## Key Open Questions

| ID | Open question | Impact and next step |
| --- | --- | --- |
| Q3 | Microphone device, shortcut conflicts, GPU runtime, and real recognition quality | Run read-only checks and local verification first. The key and duration limit are configurable details |
| Q4 | Acceptable latency and cost | Agree on the cost scope before live paid tests. Set latency and cost targets once there is a baseline |

See [ARCHITECTURE.md](ARCHITECTURE.md) for design and model choices and [DEVELOPMENT.md](DEVELOPMENT.md) for the actual environment and commands. See also the [requirements and architecture record](tasks/2026-11-21-requirements-architecture.md) and [skeleton task](tasks/2026-11-22-cli-scaffold.md).
