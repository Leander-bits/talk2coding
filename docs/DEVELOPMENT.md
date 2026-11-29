# Setup, Commands, and Verification

Updated 2026-11-28. The default command starts a push-to-talk session. You can also run diagnostics and model preparation separately.

## First-Time Setup

All steps run on Windows. You can download the public GitHub repository and Whisper weights without signing in. Prompt generation uses your own API key from the DeepSeek platform. To try local transcription first, skip step 4 and stop after viewing the transcript in step 6.

### 1. Check Your Local Environment

- Use Windows 11 x64, a microphone, Git, 64-bit Python 3.13, and VS Code. Whisper uses the CPU by default. Leave room for about 1.62 GB of model weights, Python packages, and temporary download files. [Git for Windows](https://git-scm.com/install/windows) · [Python for Windows](https://www.python.org/downloads/windows/) · [VS Code](https://code.visualstudio.com/download)
- Open PowerShell and check Git and Python. The second command should show `Python 3.13.x` and the third should show `AMD64 64`. After installing software, reopen PowerShell to pick up changes to PATH. [Using Python on Windows](https://docs.python.org/3.13/using/windows.html)

```powershell
git --version
python --version
python -c "import platform, struct; print(platform.machine(), struct.calcsize('P') * 8)"
```

### 2. Clone and Open the Project

Run these commands from the folder where you want to put the project. The last command should return `True`, meaning the entry point is in the current folder. [GitHub repository](https://github.com/Leander-bits/talk2coding)

```powershell
git clone https://github.com/Leander-bits/talk2coding.git
Set-Location .\talk2coding
Test-Path -LiteralPath .\talk2coding.py
```

In VS Code, use **File → Open Folder** to open the new `talk2coding` folder. Use **Terminal → New Terminal** and select **PowerShell**. Run the remaining commands in that terminal from the project folder. Use `Test-Path -LiteralPath .\talk2coding.py` to check the location again if needed. [VS Code terminal guide](https://code.visualstudio.com/docs/terminal/basics)

### 3. Create a Virtual Environment and Install Dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --no-cache-dir --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe talk2coding.py --check
```

Wait for each command to succeed before running the next one. Call the project's Python directly at `.venv\Scripts\python.exe`. `pip check` verifies compatibility between installed packages. `--check` loads the runtime libraries and lists audio inputs. Step 5 prepares the Whisper model. Step 6 uses the DeepSeek key when you send your first request.

### 4. Get a DeepSeek API Key and Create .env

1. Sign in to the DeepSeek platform. Open **API Keys**, create a key, and copy it in full. Use a platform account that can call the API and has enough balance. DeepSeek bills by usage. [Manage API keys](https://platform.deepseek.com/api_keys) · [First API call](https://api-docs.deepseek.com/) · [Models and pricing](https://api-docs.deepseek.com/quick_start/pricing/)
2. Copy `.env.example` in the project root. If `.env` already exists, the commands open the existing file as-is.

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) {
       Copy-Item -LiteralPath .env.example -Destination .env
   }
   notepad .env
   ```

3. Set the following three lines in `.env`. Replace the entire `YOUR_DEEPSEEK_API_KEY` placeholder with your key. Save the file as UTF-8, with the exact name `.env`, next to `talk2coding.py`. Use one `NAME=value` per line. Plain single or double quotes around values are supported. `.env.example` is a public template with an empty key. Keep the real key in local `.env` or in the process environment. [Configuration example](../.env.example)

   ```dotenv
   DEEPSEEK_API_KEY=YOUR_DEEPSEEK_API_KEY
   DEEPSEEK_BASE_URL=https://api.deepseek.com
   MODEL_NAME=deepseek-flash
   ```

| Setting | Value |
| --- | --- |
| `DEEPSEEK_API_KEY` | Your API key from the DeepSeek platform. Enter and R require this key when they call DeepSeek |
| `DEEPSEEK_BASE_URL` | The official HTTPS base URL is `https://api.deepseek.com`. Keep the template default. The OpenAI Python SDK adds `/chat/completions` |
| `MODEL_NAME` | The API model ID is `deepseek-flash`. Keep the template default |

Run `git check-ignore -- .env`. If it prints `.env`, Git ignores the local file. The app reads the config each time you press Enter to submit or R to regenerate. Variables of the same name in the current PowerShell process take priority over file values. After changing a key, save `.env` and press R to retry.

### 5. Download and Load the Whisper Model

```powershell
.\.venv\Scripts\python.exe talk2coding.py --prepare-model
```

On the first run, the app downloads a fixed revision of Whisper large-v3-turbo from Hugging Face, about 1.62 GB, into `.local/whisper/` in the project. The public weights can be downloaded anonymously. Wait for `The local Whisper model is ready.` and for the PowerShell prompt to return. Then start the recording session. The default startup command also downloads missing weights. Later runs reuse a complete cache. [Whisper weights and file list](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/tree/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf)

### 6. Record Your First Segment and Generate a Prompt

```powershell
.\.venv\Scripts\python.exe talk2coding.py
```

1. Wait for the terminal to show the selected microphone and the message starting with `Ready.` On first use, check that microphone access, app access, and desktop app access are enabled in Windows. [Windows microphone permissions](https://support.microsoft.com/en-us/windows/privacy/turn-on-app-permissions-for-your-microphone-in-windows)
2. Hold **F7** and speak after the recording message. You can ask to add a dark mode switch to the settings page and keep the current theme by default. The app attempts a live preview after about 2 seconds of audio. When it appears depends on local inference speed. Release F7 and wait for `[Segment 1]` and the full transcript.
3. Hold **F7** again to add another segment. To edit the last segment, press **E**, type the full replacement, and press Enter to save the edit.
4. Put focus in the terminal and press **Enter** to submit the draft. Copy the generated Markdown between `--- PROMPT START ---` and `--- PROMPT END ---` and paste it into Codex. The default DeepSeek instructions generate a prompt in Chinese. Audio is recorded and transcribed locally. Enter and R send the selected text and the editing instructions to DeepSeek.

| Key | Action |
| --- | --- |
| Enter | Submit the current draft and generate a prompt |
| E | Replace the last segment of the draft. Type the full replacement and press Enter to save it. Leave it blank to keep the segment. Other segments stay as they are |
| R | Make one DeepSeek request using the latest submission. Any draft recorded afterward stays available for editing |
| C | Clear the draft and last submitted transcript from memory |
| Q or Ctrl+C | Quit |

The preview and full transcript use Simplified Chinese and English terms. To test commas, say in Mandarin that the results should be written to a log file, pausing between "write to" and "the log file." Then ask to check the result in PowerShell. The cleanup should keep "write to the log file" together and keep the break before "then." Separate rules preserve `1,024`, filenames such as `app.py`, and commas inside quotes.

## Choose a Microphone or Shortcut

```powershell
.\.venv\Scripts\python.exe talk2coding.py --list-devices
.\.venv\Scripts\python.exe talk2coding.py --help
```

`--list-devices` shows the available input device numbers. The example uses device 3 and F8. Replace `3` with your microphone number. `--key` accepts F1–F12 and defaults to F7.

```powershell
.\.venv\Scripts\python.exe talk2coding.py --device 3 --key F8
```

## Start from an Existing Model Folder

If you already have compatible CTranslate2 weights, point to the complete folder containing `model.bin`, `config.json`, `preprocessor_config.json`, `tokenizer.json`, and `vocabulary.json`. Replace the example path with your own.

```powershell
.\.venv\Scripts\python.exe talk2coding.py --model-dir "D:\models\faster-whisper-large-v3-turbo"
```

## First-Run Troubleshooting

| Symptom | What to check |
| --- | --- |
| `git` or `python` is missing, or the Python version differs | Install the Windows versions in step 1. Reopen the terminal and check the version and architecture |
| `requirements.txt` or `talk2coding.py` cannot be found | Return to the cloned `talk2coding` folder and check with `Test-Path -LiteralPath .\talk2coding.py` |
| `.venv\Scripts\python.exe` cannot be found, or Whisper fails to load | Follow step 3. After switching project versions, rerun the install command in the existing `.venv`, then run `--check` |
| The model download shows `WinError 10054` or `Retrying` | A connection reset interrupted the download. If the app is retrying, let it continue. Run one download process at a time. If it eventually fails, rerun `--prepare-model`. The complete cache can be reused. Unfinished files may download again |
| The download mentions `HF_TOKEN` | You can keep downloading the public Whisper weights anonymously. The DeepSeek API key goes in `DEEPSEEK_API_KEY` |
| The microphone is unavailable or F7 conflicts with another shortcut | Check Windows microphone permissions. Use `--list-devices` to find the device and start with `--device` or `--key F8` |
| Enter asks for `DEEPSEEK_API_KEY` or returns HTTP 401 | Check the `.env` filename and the full key. Use `Test-Path Env:DEEPSEEK_API_KEY` to see if the current process has an override. It prints only True or False |
| DeepSeek returns HTTP 402 | Check the API account balance on the DeepSeek platform. After resolving the issue, press R to retry the latest submission |
| DeepSeek returns HTTP 404, HTTP 429, or a timeout | For 404, check `DEEPSEEK_BASE_URL` and `MODEL_NAME`. For 429 or a timeout, wait a little and press R to retry manually |

See the full list of [DeepSeek API errors](https://api-docs.deepseek.com/quick_start/error_codes/).

Redirected stdout and stderr use UTF-8. For a pipeline in Windows PowerShell 5.1, you can set `[Console]::OutputEncoding = [Text.Encoding]::UTF8` in the current session.

## Development Environment and Checks

Local verification used Windows 11 x64, CPython 3.13.2, and the project `.venv`. Direct dependencies are `sounddevice 0.5.6`, `faster-whisper 1.2.1`, and `openai 3.57.0`. PyAV is pinned to 18.1.1 because PyAV 19 removed `metadata_errors`, which the faster-whisper 1.2.1 WAV decoder uses. GPU inference still needs verification.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q talk2coding.py
.\.venv\Scripts\python.exe talk2coding.py --check
.\.venv\Scripts\python.exe scripts/sync_instructions.py --check
git diff --check
```

Windows CI checks dependencies, compilation, in-memory WAV decoding, preview, and Chinese text cleanup, and runs `--check`. Inline checks cover growing text, wrapping in narrow terminals, empty or failed jobs, Simplified Chinese conversion, Cyrillic filtering, commas, question marks, negatives, numbers, filenames, and quoted text. These checks can run offline with no interactive terminal, recording, model weights, or paid API.

## Evidence and Open Checks

The English terminal text was checked with `--help`, `--check`, and `--list-devices`. Invalid keys, redirected input, and an incomplete local model folder returned the expected errors. A simulated session verified the live preview label, editing messages, and prompt markers. The OpenAI SDK with a mock transport verified the English HTTP 401 message and the unchanged Chinese system prompt. The two offline Windows workflow checks passed. Device names come from Windows and may appear in the system language.

The setup guide was checked by cloning the public repository, creating the project virtual environment, and copying `.env.example`. The existing local environment passed `pip check` and `--check`. `--prepare-model` loaded the cached model offline.

After switching back to Whisper, we reinstalled `requirements.txt` in the project `.venv`. `pip check`, `--check`, and the Windows CI in-memory WAV check passed. A connection reset interrupted the weight download. Resuming by byte range produced the publisher's SHA-256 checksum. With the cache restored, `--prepare-model` loaded the model offline, the app transcribed a synthetic Mandarin WAV locally, and the default command entered F7 standby in PowerShell. [Weight checksum](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/blob/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf/model.bin)

The OpenAI SDK is installed in the project virtual environment. An actual SDK instance with mock HTTP responses verified the request path, auth header, model name, that only the current text and fixed instructions were sent, and API error and truncation handling. Local audio input enumeration, the default input format check, and F7 key state polling passed. Synthetic WAV decoding and resampling, recording callbacks, and shortcut session logic passed local or mock checks.

The full Whisper weights are cached locally. In an offline CPU comparison using the same synthetic Mandarin recording, the older version produced no punctuation and the newer version split the transcript into four sentences. Both mistook the Mandarin word for "retry" for the word meaning "to value or take seriously." E lets the user fix it before submitting. This was one synthetic sample. Punctuation coverage for real speech still needs sampling. Before removal of the three independent test files, 23 checks ran for shortcuts, title validation, punctuation, live preview, and mocked requests.

A 20.71-second synthetic Mandarin sample was replayed at its original speed in an interactive PowerShell terminal. The first preview appeared after about 3.43 seconds. The final preview spanned four lines and kept the start and end. A preview can still contain repeated text or fillers joined to nearby speech. The full transcript kept the instruction "do not change the configuration," removed standalone fillers, and ended with a question mark.

After the comma and language changes, a 16.5-second synthetic Mandarin sample with English terms was replayed in PowerShell. Both the preview and full transcript kept "write to the log file" together and retained `PowerShell`. The conditional "if the build fails, keep the logs" kept its comma. The model still sometimes replaced the Mandarin word for "inside" with a similar-sounding word meaning "example" or "strength." Mixed text and mock language detection verified Traditional Chinese and Cyrillic cleanup.

See the [Whisper language and comma task](tasks/2026-11-28-whisper-language.md) and [Whisper live preview task](tasks/2026-11-28-whisper-live-preview.md) for details. Earlier records cover [shortcuts, punctuation, and prompts](tasks/2026-11-22-punctuation-and-repeat.md), [live transcription](tasks/2026-11-22-live-transcript.md), and [recording and DeepSeek](tasks/2026-11-22-record-and-generate.md). Live microphone speech, VS Code focus changes, measured accuracy, and paid API requests still need separate verification.
