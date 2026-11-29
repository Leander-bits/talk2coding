# Architecture and Key Decisions

Updated 2026-11-28. The first version supports push-to-talk recording, local transcription, and requests through the OpenAI SDK. See the [verification record](DEVELOPMENT.md) for hardware and paid API checks.

## Current Structure

`talk2coding.py` is the single application file. The `if __name__ == "__main__":` guard calls `main()`. The main thread handles the keyboard, session, and terminal output. The PortAudio callback writes to a bounded PCM buffer. While recording, the main thread sends a snapshot of the unconfirmed PCM to one background thread from the standard library. After a pause and a successful recognition result, the preview keeps the text for that part and starts future work after it. On release, the app closes the audio stream, waits for the current preview job to exit, then transcribes the full recording. The model runs one job at a time. Importing the file loads only the standard library and defines the program objects.

| Path | Responsibility |
| --- | --- |
| `talk2coding.py` | Terminal controls, recording, transcription, configuration, and generation |
| `.env.example` | Three DeepSeek settings with no credentials |
| `requirements.txt`, `constraints.txt` | Pinned direct dependencies and the PyAV compatibility constraint |
| `.github/workflows/template-checks.yml` | Rule consistency and offline Windows checks |
| `.local/whisper/` | Downloaded model cache ignored by Git |

```mermaid
flowchart LR
  K["Hold the recording key"] --> R["Local microphone"]
  R -->|"Take unconfirmed audio while recording"| V["Local Whisper preview"]
  V --> L["Show a growing multiline preview"]
  R -->|"Release and close the device"| A["Local Whisper full transcription"]
  A --> T["Show and add text in the terminal"]
  T -->|"Add more speech"| K
  T -->|"Enter to submit or R to regenerate"| D["Request DeepSeek through the OpenAI SDK"]
  D --> P["Print prompt in terminal"]
  P --> U["User copies it into Codex"]
```

## Entry Points, Inputs, and Outputs

| Function | Input | Behavior and output |
| --- | --- | --- |
| `main()` | Command line and terminal | Runs diagnostics or model preparation, checks the microphone, prepares the model, and starts the session |
| `run_session(...)` | Loaded model, microphone, key name | Shows segments and handles adding speech, replacing the last segment, clearing, submitting, and regenerating |
| `record_segment(...)` | PortAudio device, function key, and preview controller | Captures mono 16-bit PCM while the key is held, polls preview results, closes the stream, and returns the full WAV in memory |
| `LivePreview` | Loaded model, bounded PCM buffer | Tries the first preview after about 2 seconds. Updates when there is about 1 more second of audio and the worker is idle. Keeps confirmed text |
| `transcribe_preview(...)` | Unconfirmed PCM, sample rate, Whisper | Uses VAD to separate speech before a pause from ongoing speech. Considers confirming a phrase after about 1 second of silence if the phrase is complete. For short audio, reuses the shorter encoded input for language detection and decoding. Decodes in Mandarin or English |
| `transcribe_segment(...)` | Full in-memory WAV, Whisper | Uses word timestamps to add punctuation conservatively, then calls `clean_transcript(...)` for punctuation and filler cleanup |
| `read_deepseek_config(...)` | Project-root `.env` and process environment | Returns the key, HTTPS API base URL, and model. An environment variable takes priority over the file setting |
| `generate_prompt(...)` | Selected transcript and configuration | Sends one text request through the OpenAI SDK and returns the full Markdown body |

The app checks the configurable key with Win32 `GetAsyncKeyState`. The default is F7. It uses `msvcrt` for commands from the terminal. Release, Esc, dropped frames, or exit close the audio stream. A segment can last at most 120 seconds. The terminal redraws the preview across multiple lines based on its width. Text above the editable area remains in scrollback. New audio can change the end of the preview. Long speech without pauses uses standard Whisper decoding, so updates depend on inference time. New key presses are not queued during full transcription or generation. Successful generation clears the submitted draft. Failure keeps the text for a manual retry. [Win32 key state](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getasynckeystate) · [Python console input](https://docs.python.org/3.13/library/msvcrt.html)

## Models, Dependencies, and Data Boundaries

- `sounddevice 0.5.6` captures audio into memory. `faster-whisper 1.2.1` runs Whisper large-v3-turbo on CPU with `int8` precision. The default first run downloads MIT-licensed CTranslate2 weights at a fixed revision. The app can load a complete cache or a directory supplied with `--model-dir`. PyAV is pinned to 18.1.1 for decoder compatibility. If measured accuracy or delay is poor, compare GPU inference, Whisper large-v3, or Qwen3-ASR on the same samples. [Weights](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/commit/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- `openai 3.57.0` calls the user's compatible DeepSeek HTTPS endpoint. This replaced the initial standard-library HTTP plan. The defaults are `https://api.deepseek.com` and `deepseek-flash`. Set `DEEPSEEK_BASE_URL` and `MODEL_NAME` to override them. [OpenAI Python API](https://developers.openai.com/api/reference/python/resources/chat/subresources/completions/methods/create) · [DeepSeek setup](https://api-docs.deepseek.com/quick_start)
- Enter sends the draft. R makes one new request from the latest submission in memory and keeps any draft recorded since then. C clears both. Release a key before submitting again. SDK retries are disabled. The request contains only the selected transcript and fixed editing instructions. The terminal prints the full Markdown after validating its headings.
- Preview and full transcription share text cleanup. The decoder uses English when detection chooses English and Mandarin otherwise. Built-in Windows ICU converts Han characters to Simplified Chinese. The output retains Han characters, Latin letters, numbers, and punctuation. It filters other letters, including Cyrillic, Japanese kana, and Korean letters. [Windows ICU API](https://learn.microsoft.com/en-us/windows/win32/intl/international-components-for-unicode--icu-)
- Comma insertion uses pauses and Chinese clause cues such as the words for "then" or the result marker in an if-then sentence. Cleanup rejoins clearly broken prepositional and verb-object phrases. Number separators and punctuation inside quotes are kept. Clear questions get question marks. Cleanup removes standalone Chinese fillers that mean "um", "uh", or "I mean".

See [PROJECT.md](PROJECT.md) for acceptance criteria and [DEVELOPMENT.md](DEVELOPMENT.md) for running and testing the app.
