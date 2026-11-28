# talk2coding

[简体中文](README.md) | English

Hold **F7** in VS Code's PowerShell terminal to see a growing local Whisper preview that wraps across lines. Transcripts use Simplified Chinese and English terms. Release the key for the complete transcript with punctuation and common standalone fillers cleaned up. Press **E** to replace the last draft segment, **Enter** to generate a DeepSeek prompt for Codex, or **R** to generate again using the last submission.

## First run on Windows

You need Git, 64-bit Python 3.13, VS Code, and a microphone. Clone the repository and install its Python dependencies from PowerShell. [Detailed setup in Chinese](docs/DEVELOPMENT.md#首次使用)

```powershell
git clone https://github.com/Leander-bits/talk2coding.git
Set-Location .\talk2coding
python -m venv .venv
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --no-cache-dir --only-binary=:all: -r requirements.txt
```

To generate prompts, create a DeepSeek API key and use the template to create `.env` in the repository root. Paste your key after `DEEPSEEK_API_KEY=`, then save the file with the template's API URL and model name. You can skip this step to try local transcription. [Create a DeepSeek API key](https://platform.deepseek.com/api_keys) · [Configuration template](.env.example)

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
notepad .env
```

Open the `talk2coding` folder in VS Code and use its PowerShell terminal. The first command downloads about 1.62 GB of public Whisper model files. When it reports that the model is ready (`本地 Whisper 模型已就绪。`), run the second command. Later starts use the local cache.

```powershell
.\.venv\Scripts\python.exe talk2coding.py --prepare-model
.\.venv\Scripts\python.exe talk2coding.py
```

Once the app shows `已就绪`, hold **F7** to speak, release it to confirm the transcript, and press **Enter** to generate a prompt. [Walkthrough and troubleshooting in Chinese](docs/DEVELOPMENT.md#首次使用)

## Project layout

| Path | Purpose |
| --- | --- |
| `talk2coding.py` | Terminal session, recording, transcription, and DeepSeek requests |
| `requirements.txt`, `constraints.txt` | Python dependencies and version constraints |
| `.github/workflows/` | CI checks |
| `docs/` | [Requirements](docs/PROJECT.md), [architecture](docs/ARCHITECTURE.md), and [verification](docs/DEVELOPMENT.md) in Chinese |

[MIT license](LICENSE)
