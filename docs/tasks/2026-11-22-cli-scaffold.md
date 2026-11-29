# Task: Build the talk2coding CLI Skeleton

Status: The skeleton was implemented and checked locally on 2026-11-22.

## Goals and Acceptance

- Turn the confirmed single-file design into a Windows CLI that can be installed, started, and checked.
- This phase covered the skeleton and check setup. Push-to-talk recording, model inference, and DeepSeek calls were planned for the first feature release.
- [x] Install wheels in the project virtual environment. Start the CLI, show help, and list audio inputs. Switch between the two README languages used at this stage.
- [x] Show help without dependencies. Fail when runtime dependencies are missing. Keep device numbers when filtering and verify in-memory WAV decoding.

## Plan and Approval

- [x] Check the repository, architecture, and environment. Confirm there was no app code or project virtual environment.
- [x] Add a single-file entry point, pin two direct dependencies, add a compatibility constraint and standard-library tests, and set up Windows CI.
- [x] Review actual results, the diff, and the docs.
- The user approved local implementation and installation of the required dependencies listed in the plan. Installation used the project `.venv`. PyAV was already a transitive dependency, so this work only constrained its version.
- Follow AGENTS.md to confirm the scope of later paid requests and remote writes.

## Verification and Handoff

| Command or check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| `python -m venv .venv` and `pip install --only-binary=:all: -r requirements.txt` | Windows 11 x64 and Python 3.13.2 | Local dependencies installed. The initially selected PyAV 19.0.2 failed to decode. Pinning 18.1.1 made the actual check pass |
| `talk2coding.py`, `--help`, and `--list-devices` | Project virtual environment | All exited successfully. The list showed 10 audio input entries |
| `unittest discover -s tests -v` | Project virtual environment | Four tests passed |
| `pip check`, `compileall`, rule consistency, and Git diff checks | Project virtual environment and repository root | Passed |

- Key files include the [app entry point](../../talk2coding.py), [dependencies](../../requirements.txt), [compatibility constraint](../../constraints.txt), [development guide](../DEVELOPMENT.md), [architecture](../ARCHITECTURE.md), and the bilingual README used at that stage.
- VS Code focus changes, microphone capture, model inference, paid API calls, and hosted GitHub jobs still needed verification under the [project acceptance criteria](../PROJECT.md).
- See the later [A1–A14 audit and fixes](2026-11-22-scaffold-acceptance-audit.md).
