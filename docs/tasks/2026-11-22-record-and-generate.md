# Task: Record, Transcribe, and Generate a Prompt on Default Launch

Status: The first version is implemented. See the local model and integration results below. Recorded on 2026-11-22.

## Goals and Acceptance

- Replace the launch behavior that only listed devices with a recording session. By default, hold F7 to speak. Release F7 to see the Whisper transcript, then press Enter to combine the current segments and generate a prompt.
- Keep help and device diagnostics. The OpenAI SDK can use `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL`, and `MODEL_NAME` from the user's existing project `.env` file.
- [x] Verify that the default command enters the session, device diagnostics exit on their own, releasing F7 closes the stream, and dropped frames leave earlier valid segments intact.
- [x] Use the real SDK with a mock HTTP transport to verify the request path and body, response handling, and explicit retries.
- [ ] Test key focus, accuracy, and the end-to-end experience in VS Code with a consenting speaker. A paid API call needs separate approval.

## Plan and Approval

- [x] Review the existing scaffold, model choice, SDK, and environment compatibility.
- [x] Implement the recording session, configuration loading, model cache, and text generation in one file. Run unit and component checks.
- [x] Update the development guide, architecture, and bilingual README files.
- The user requested the OpenAI Python SDK. Version `openai 3.57.0` was installed as a project-local dependency. The Whisper weights use the ignored project folder `.local/whisper/`. The user's `.env` was never opened during the work, and its credentials were never used to make a request.

## Verification and Handoff

| Command or check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| `pip install -r requirements.txt`, `pip check` | Windows 11 x64, project Python 3.13.2 | The SDK installed successfully and dependency checks passed. |
| `talk2coding.py --check`, `--help`, local device and Win32 probes | No recording or credentials required | Found 10 input device entries. The default device accepted 44.1 kHz, 16-bit mono audio. The F7 query returned a Boolean state. |
| `talk2coding.py --prepare-model` | Pinned public revision and project cache | Metadata and some model data were available. The full download did not finish. One partial file reached about 430 MB. Later checks showed that the download library used a separate temporary file for each process, so downloads could not be guaranteed to resume across processes. |
| `unittest discover -s tests -v` | Synthetic WAV, simulated keys and recording callbacks, mock SDK transport | All 17 tests passed. They covered default launch, stream release and dropped frames, segment accumulation, configuration precedence, request contents, and response validation. |
| `compileall`, instruction sync check, `git diff --check` | Local machine | Passed. |

- The [development guide](../DEVELOPMENT.md) covers first-time setup, configuration, changing the recording key, choosing a device, and using an offline model folder.
- Human speech recording, real focus changes, the A7 accuracy measurements, the A14 performance baseline, and real DeepSeek calls still need acceptance testing. The mock responses verified only the SDK wiring.
