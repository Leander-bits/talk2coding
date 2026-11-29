# Task: Update Shortcuts, Chinese Punctuation, and Prompt Format

Status: Implementation and local verification completed on 2026-11-22.

## Goals and Acceptance

- [x] Remove U. Use E to replace the last draft segment. Use R to repeat the latest submission and keep any draft recorded afterward. Holding R sends one request.
- [x] Add punctuation to Chinese transcriptions using Whisper's punctuated example and word timestamps. Keep existing punctuation, technical terms, and negatives.
- [x] At this stage, require DeepSeek to return only five fixed Markdown headings. Use R to regenerate an output with the wrong headings.
- [x] After verification, remove the three test files named by the user and update the GitHub workflow.

## Plan and Approval

- [x] Review the implementation, cache, and hardware and compare the model docs.
- [x] Implement shortcut, punctuation, and prompt changes. Run the previous checks and the new regression checks.
- [x] Remove the three independent test files and their caches after verification.
- Approval covered local changes, tests, and removal of the specified test files. Model switching remained an option. This phase kept the existing model and runtime dependencies.

## Model Choice

The test machine had an RTX 4060 Laptop GPU with about 8 GiB VRAM and about 15.2 GiB RAM. Missing punctuation can make long sentence boundaries and the scope of constraints unclear. The first choice was to keep the cached Whisper large-v3-turbo. Give the decoder a Chinese example with punctuation, then use longer pauses between words to add commas and missing periods conservatively after release. [faster-whisper source](https://github.com/SYSTRAN/faster-whisper/blob/v1.2.1/faster_whisper/transcribe.py)

- If Chinese words are correct and punctuation still needs work, compare FunASR CT-Transformer, which adds punctuation to Chinese and English text. It requires separate weights and a runtime. [FunASR punctuation model](https://github.com/modelscope/FunASR/blob/main/funasr/models/ct_transformer/model.py)
- If Chinese words and English technical terms are often wrong, try Qwen3-ASR-0.6B first. Use the same recording on this machine to compare punctuation, constraint words, and the delay after release. Its Transformers backend needs Windows dependency and resource checks. The upstream model supports Chinese and English. Local quality was still unknown. [Qwen3-ASR](https://github.com/QwenLM/Qwen3-ASR) · [0.6B model card](https://huggingface.co/Qwen/Qwen3-ASR-0.6B-hf)

## Verification and Handoff

| Check | Actual result |
| --- | --- |
| `python -m unittest discover -s tests -v` | 23 tests passed before removal. They covered R's submission source and key-repeat guard, E, removal of U, heading validation, punctuation, and mock HTTP |
| Full Whisper model and the same synthetic Mandarin sample on the local offline CPU in int8 | The old version produced no punctuation. The new version produced four periods. They took about 14.00 and 13.82 seconds, respectively. Both mistook the Mandarin word for "retry" for the word meaning "to value or take seriously" |
| Dependencies, compilation, CLI diagnostics, CI in-memory WAV decoding, rule consistency, and document diff checks | Local checks passed. Hosted GitHub execution and paid requests still needed verification |

- The recognition result came from one synthetic recording. The user's real recordings and live DeepSeek were outside this round of testing.
- The [development guide](../DEVELOPMENT.md) records shortcuts and check commands.
