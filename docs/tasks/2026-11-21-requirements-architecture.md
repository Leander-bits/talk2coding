# Task: Confirm First-Version Requirements and Propose the Architecture

Status: The user confirmed the requirements and first-version architecture.

Date: 2026-11-21.

## Goals and Acceptance

- Turn long, repetitive, or hard-to-follow spoken development requests into a prompt for a coding AI. Run and display the result in VS Code PowerShell. Control capture with a push-to-talk key.
- This phase covered research and documentation only. Application code, recording, dependency installation, model downloads, and live DeepSeek requests were outside its scope. The rules template, sync script, and CI remained part of the project.
- [x] Record confirmed requirements, the proposed first-version scope, the full data flow, proposed modules, the ASR choice and rationale, and draft criteria PROJECT A1–A14.
- [x] Record idle capture, stop on release, busy input, duration limits, silence, permission and device failures, ASR and API errors, data retention, and exit cleanup.
- [x] Confirm Q1 and Q2 on 2026-11-22. Use the official DeepSeek-V4.1-Flash service. Show the transcript on release, allow more segments, and use Enter to generate one prompt.
- [ ] Implement and verify in a later phase with separate approval.

## Plan and Approval

- [x] Inspect the implementation and tests for a baseline. The working tree was clean and there was no app, dependency list, feature test, or directory rule.
- [x] Deliver read-only hardware checks, official source research, requirements, architecture, environment docs, and the bilingual README used at that time. This phase added no application code or dependencies.
- [x] Review the full tracked diff and new task record. Check local links, encoding, whitespace, the distinction between facts and proposals, and consistency between the two README languages.
- The user approved reading the rules and project docs, inspecting the repository, defining checkable acceptance criteria, and having the AI fill in the docs. This covered read-only research and reversible local document edits.
- This phase had no high-impact action awaiting approval. Installing candidate runtime dependencies required explicit approval under AGENTS.md. Live API tests would need a target endpoint and model, request count or budget, and allowed text. The phase did not require a key or call approval.

## Verification and Handoff

| Command or manual check | Environment and prerequisites | Actual result |
| --- | --- | --- |
| `git status --short`, file inventory, and project docs review | Repository root before editing | Clean working tree with the general template. No app code, dependency config, feature tests, or directory rules found |
| `python --version` | Existing PowerShell | Python 3.13.2. App dependency compatibility was outside this check |
| Read-only CIM hardware and `nvidia-smi` queries | Local Windows machine | Ryzen 7 7840H, 15.2 GiB RAM, and an RTX 4060 Laptop GPU with 8188 MiB. Inference libraries still needed verification |
| Check official sources | Anonymous web access | Proposed large-v3-turbo with faster-whisper and checked how the old DeepSeek name was routed. ARCHITECTURE.md records the full source links |
| `python scripts/sync_instructions.py --check` | Existing Python, read-only check | Core rules matched the Copilot copy. The check left the generated file alone |
| `git diff --check` | Documentation edits | Passed with no whitespace errors |
| Inline Python documentation check using no new script | Six changed Markdown files, including the new task record | UTF-8, LF, final newlines, trailing whitespace, fenced blocks, and local links passed |

- PROJECT recorded requirements, open questions, and draft criteria. ARCHITECTURE recorded the proposed structure, model choice, and state flow. DEVELOPMENT recorded the actual environment and checks that did not run. The two README languages described the same stage.
- Feature tests, shortcut and microphone checks, model inference, and paid API calls were outside this requirements phase. PowerShell's default encoding first garbled Chinese text. Reading with explicit UTF-8 fixed the display. The file encoding was already sound.
- On 2026-11-22 the user confirmed a single Python file, Win32 key-state polling, and standard-library HTTPS, and approved installing the listed project-local dependencies. See the [CLI skeleton task](2026-11-22-cli-scaffold.md).
