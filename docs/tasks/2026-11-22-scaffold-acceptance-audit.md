# Task: Review the First Release Criteria and CLI Scaffold

Status: The acceptance review and scaffold fixes are complete. Recorded on 2026-11-22.

## Goals and Acceptance

- Review the code and documentation against [PROJECT A1–A14](../PROJECT.md#acceptance-criteria). Run the current CLI and fix issues that can be reproduced.
- [x] Normal flow. Run startup, help, and the device list locally. Review the entry point, code organization, and installed dependencies.
- [x] Edge cases and failures. Check empty device lists, missing dependencies, audio library initialization and device query failures, unknown arguments, and repeated runs.
- [x] Record the evidence and gaps for each acceptance criterion.

## Plan and Approval

- [x] Review the workspace and earlier task records. Run the four existing tests and static checks to find issues to reproduce.
- [x] Add regression cases and fix CLI output encoding and dependency initialization error handling.
- [x] Rerun checks and review data flow, repeated actions, and structure.
- Approval covered local review, checks, and fixes. Recording, model inference, and prompt generation were later implementation work. Remote runs and real paid verification required approval under the repository rules.

## Criterion-by-Criterion Review

| ID | Result | Evidence and remaining checks |
| --- | --- | --- |
| A1 | Passed | The architecture document identifies the single-file entry point, current responsibilities, recording states and processing order for the first release, data boundaries, error handling, and model choice. The code agrees with the document. |
| A2 | Unverified | The scaffold only listed devices and exited. The 30-second idle period and live microphone state needed testing after the session was implemented. |
| A3 | Unverified | The recording key, audio stream, and session handling were pending. Ten hold-and-release cycles and the start and end of each recording could not be tested. |
| A4 | Unverified | The hotkey and terminal submission were pending. Focus changes between VS Code panels could not be tested. |
| A5 | Partly passed | Two real device scans in Windows PowerShell each returned 10 input device entries. Tests verified preserved device numbers, empty results, audio library initialization failure, and query errors. Opening a stream on the selected or default device, permission denial, sample rates, and recovery after unplugging still needed testing. |
| A6 | Unverified | Short presses, silence and noise filtering, and the 120-second recording limit needed testing after recording and transcription were implemented. |
| A7 | Unverified | A synthetic WAV in memory verified decoding and resampling. Speech inference and samples from consenting speakers had yet to run. |
| A8 | Unverified | Segment buffering, editing, undoing, clearing, and submission with Enter were pending. |
| A9 | Unverified | The prompt processing logic was pending, so the five fixed transcript types could not be used to verify generation. |
| A10 | Unverified | The CLI could display diagnostics. Prompt generation and pasting into Codex needed testing with the full workflow. |
| A11 | Unverified | The DeepSeek call and session retries were pending. Missing API keys and service failures could not be tested. |
| A12 | Unverified | Both real device scans exited normally. Queue overflow while recording, repeated key presses, cancellation, and exit cleanup needed the session implementation. |
| A13 | Partly passed | Static review confirmed that there was no code path to open an audio stream or call an API. The default launch passed a Python audit probe. The probe detected no network connections, new processes, or file writes, except that PortAudio opened Windows `NUL` during initialization. Network, storage, and log boundaries still needed testing with the full workflow. |
| A14 | Unverified | No model was loaded and no speech sample was run. CPU and GPU latency and resource baselines were still needed. |

## Verification and Handoff

| Command or check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| `python -m unittest discover -s tests -v` | Windows 11 x64, PowerShell 5.1, project Python 3.13.2 | The four existing tests passed. The added checks found two failures and one error before the fixes. All seven tests passed after the fixes. |
| `python talk2coding.py`, `--help`, `--list-devices`, unknown arguments | Real local CLI, including subprocess pipes configured for CP1252 | Startup and help worked. Both device scans returned the same number of entries. Unknown arguments returned exit code 2. |
| `pip check`, `compileall`, read-only instruction sync check, `git diff --check` | Repository root and project virtual environment | Passed. |
| AST, import probe, workflow YAML, Markdown links | Local static and import checks | Passed. The single file had clear responsibilities and a guarded module-level entry point. No nested functions or application dependency loads at import time were found. |

- **Fix 1.** Redirecting output with CP1252 caused a `UnicodeEncodeError` in the Chinese help text and rendered missing-dependency diagnostics as literal escapes. Redirected standard output and standard error now use UTF-8. Tests covered Chinese help and failure diagnostics.
- **Fix 2.** `sounddevice` initializes PortAudio on import and can raise `PortAudioError` if initialization fails. The previous handler covered import and OS errors. A simulated import failure verified that the CLI displayed a dependency diagnostic and returned exit code 1 after the fix. The test left the system audio service running.
- **Check scope.** Bytecode compilation passed. A separate package build and browser page did not apply to this script. GitHub-hosted jobs were not run. Real recording, model inference, and paid API calls were not tested together.
- **Result.** A1 passed. A5 and A13 partly passed. The other 11 criteria needed implementation and integration testing. Use the commands in the [development guide](../DEVELOPMENT.md) to rerun the scaffold checks.
