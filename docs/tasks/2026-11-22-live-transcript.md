# Task: Show Live Transcription While Holding the Recording Key

Status: Implementation and local verification completed on 2026-11-22.

## Goals and Acceptance

- [x] Show a Whisper preview while F7 is held. On release, close the microphone stream and transcribe the full segment. Allow more segments.
- [x] Keep Enter as the submission boundary. Send only full segments to the existing generation flow and keep preview jobs bounded.
- [x] Check that normal startup prepares the model automatically. Explain how the cache and interrupted downloads work.

## Plan and Approval

- [x] Check the previous implementation and 17 baseline tests. Review the local cache and installed download library again.
- [x] Use one standard-library background thread to preview a short audio window. Keep full transcription on release. Update tests, the README, and project docs.
- [x] Rerun local tests, compilation, dependency checks, and rule consistency checks.
- This phase covered local implementation and testing. Model downloads and paid API use followed the existing project rules.

## Verification and Handoff

| Check | Environment | Actual result |
| --- | --- | --- |
| `python -m unittest discover -s tests -v` | Windows project virtual environment with mock audio streams, key states, model results, and downloads | 20 tests passed. They covered preview before release, microphone closure and full transcription afterward, a slow model without a backlog, preview clearing, loading a complete cache, and automatic download for an incomplete one |
| `--check` and `--help` | Actual Windows CLI | Both succeeded. Help described the live transcription flow and diagnostics listed 10 audio input entries |
| `compileall`, `pip check`, rule consistency, and `git diff --check` | Project root | Passed |

- At this stage the local model cache held only incomplete files. Live Whisper inference, preview delay, and Chinese recognition quality needed verification after the download.
- The local Hugging Face library's temporary file behavior was checked. A complete cache can be reused. A new process may restart the unfinished download. The default command downloads automatically, and `--prepare-model` can download ahead of time.
- See the [development guide](../DEVELOPMENT.md) for usage and [ARCHITECTURE.md](../ARCHITECTURE.md) for the design.
