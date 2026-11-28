# 环境、命令与验证

更新于 2026-11-28。默认命令进入按键录音会话。诊断命令和模型准备可单独运行。

## 首次使用

全流程在 Windows 上完成。GitHub 仓库和 Whisper 权重都支持匿名下载。生成 prompt 时，使用你自己在 DeepSeek 开放平台创建的 API Key。只想先试本地转写，可以暂时跳过第 4 步，在第 6 步录音后直接查看转写。

### 1. 确认本机环境

- 准备 Windows 11 x64、麦克风、Git、64 位 Python 3.13 和 VS Code。Whisper 默认使用 CPU。为约 1.62 GB 的权重、Python 依赖和下载临时文件留出磁盘空间。[Git for Windows](https://git-scm.com/install/windows) · [Python for Windows](https://www.python.org/downloads/windows/) · [VS Code](https://code.visualstudio.com/download)
- 打开 PowerShell 检查 Git 和 Python。以下第二个命令应显示 `Python 3.13.x`，第三个命令应显示 `AMD64 64`。安装软件后，重新打开 PowerShell 以加载新的 PATH。[Python Windows 使用说明](https://docs.python.org/3.13/using/windows.html)

```powershell
git --version
python --version
python -c "import platform, struct; print(platform.machine(), struct.calcsize('P') * 8)"
```

### 2. 克隆并打开项目

先在你希望存放项目的父目录运行以下命令。最后一条应输出 `True`，表示当前目录中存在程序入口。[GitHub 仓库](https://github.com/Leander-bits/talk2coding)

```powershell
git clone https://github.com/Leander-bits/talk2coding.git
Set-Location .\talk2coding
Test-Path -LiteralPath .\talk2coding.py
```

在 VS Code 中用「文件 → 打开文件夹」打开新克隆的 `talk2coding` 文件夹，再用「终端 → 新建终端」打开 **PowerShell**。此后的命令都在这个终端、这个目录执行。可以再次运行 `Test-Path -LiteralPath .\talk2coding.py` 确认位置。[VS Code 终端说明](https://code.visualstudio.com/docs/terminal/basics)

### 3. 创建虚拟环境并安装依赖

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --no-cache-dir --only-binary=:all: -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe talk2coding.py --check
```

每条命令成功后再执行下一条。`.venv\Scripts\python.exe` 是项目自己的 Python，可以直接调用。`pip check` 检查已安装包之间的依赖关系，`--check` 加载运行库并枚举音频输入设备。Whisper 权重在第 5 步准备，DeepSeek 凭证在第 6 步首次发送请求时使用。

### 4. 获取 DeepSeek API Key 并创建 .env

1. 登录 DeepSeek 开放平台，在「API Keys」页面创建一个 API Key，复制完整的密钥。使用能发起 API 请求、余额充足的开放平台账号。DeepSeek 根据调用用量计费。[DeepSeek API Key 管理](https://platform.deepseek.com/api_keys) · [首次调用 API](https://api-docs.deepseek.com/zh-cn/) · [模型与价格](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)
2. 在项目根目录复制 `.env.example`。以下命令在 `.env` 已存在时会直接打开现有文件。

   ```powershell
   if (-not (Test-Path -LiteralPath .env)) {
       Copy-Item -LiteralPath .env.example -Destination .env
   }
   notepad .env
   ```

3. 在 `.env` 中设置以下三行，把 `YOUR_DEEPSEEK_API_KEY` 整个替换成自己的密钥。文件名应为 `.env`，与 `talk2coding.py` 同级，用 UTF-8 保存。每行写作 `名称=值`，可用普通单引号或双引号包住值。`.env.example` 是可以公开提交的空模板，真正的密钥只保存在本地 `.env` 或进程环境变量中。[配置模板](../.env.example)

   ```dotenv
   DEEPSEEK_API_KEY=YOUR_DEEPSEEK_API_KEY
   DEEPSEEK_BASE_URL=https://api.deepseek.com
   MODEL_NAME=deepseek-flash
   ```

| 配置项 | 应填写的值 |
| --- | --- |
| `DEEPSEEK_API_KEY` | DeepSeek 开放平台生成的 API Key。按 Enter 或 R 调用 DeepSeek 时必填 |
| `DEEPSEEK_BASE_URL` | 官方 HTTPS API 根地址为 `https://api.deepseek.com`，可以保留模板默认值。程序使用 OpenAI Python SDK 追加 `/chat/completions` |
| `MODEL_NAME` | API 模型标识为 `deepseek-flash`，可以保留模板默认值 |

在终端运行 `git check-ignore -- .env`，输出 `.env` 表示本地文件被 Git 忽略。程序按 Enter 提交或按 R 重新生成时读取配置。当前 PowerShell 进程中的同名环境变量优先于文件。更换密钥后可以保存 `.env` 再按 R 重试。

### 5. 下载并加载 Whisper 权重

```powershell
.\.venv\Scripts\python.exe talk2coding.py --prepare-model
```

首次执行时，程序会联网从 Hugging Face 下载固定版本的 Whisper large-v3-turbo，约 1.62 GB，保存到项目的 `.local/whisper/`。下载公开权重可以匿名进行。看到「本地 Whisper 模型已就绪。」并回到 PowerShell 提示符后，可以启动录音会话。运行默认启动命令时，程序也会自动补齐缺失的权重。后续启动会直接使用完整缓存。[Whisper 权重和文件列表](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/tree/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf)

### 6. 录第一段话并生成 prompt

```powershell
.\.venv\Scripts\python.exe talk2coding.py
```

1. 等终端显示所选麦克风和「已就绪」。首次使用麦克风时，确认 Windows 设置中的麦克风访问、应用访问和桌面应用访问已经开启。[Windows 麦克风权限](https://support.microsoft.com/zh-cn/windows/privacy/turn-on-app-permissions-for-your-microphone-in-windows)
2. 按住 **F7**，看到「录音中」后说话。例如「给设置页增加一个深色模式开关，默认保持现有主题」。录到约 2 秒音频后开始尝试实时预览，显示时间还取决于本机推理速度。松开 F7 后等待 `[第 1 段]` 和整段文字。
3. 可以再次按住 **F7** 追加一段。若上一段文字需要调整，按 **E**，输入替换文字后按 Enter 确认编辑。
4. 把焦点放在终端，按 **Enter** 提交当前草稿。看到 `--- PROMPT 开始 ---` 和 `--- PROMPT 结束 ---` 后，复制两者之间的 Markdown 正文，粘贴到 Codex。录音和转写在本机进行，Enter 和 R 会把待整理的文字及整理指令发送给 DeepSeek。

| 键 | 作用 |
| --- | --- |
| Enter | 提交当前草稿并生成 prompt |
| E | 整段替换草稿的最后一段。输入正确全文后按 Enter 确认编辑，留空保留，其他段不动 |
| R | 用最近一次提交的转写重新请求 DeepSeek。每次按下发起一次新请求，后录的草稿可继续编辑 |
| C | 清空草稿和内存中最近一次提交的转写 |
| Q 或 Ctrl+C | 退出 |

预览和整段转写都使用简体中文和英文词汇。可试读「请把结果写入」，停顿后继续说「日志文件，然后在 PowerShell 里检查」。合适的断句会把「写入日志文件」连在一起，在「然后」前保留分隔。数字 `1,024`、文件名 `app.py` 和引号内逗号有单独的保留规则。

## 选择麦克风和快捷键

```powershell
.\.venv\Scripts\python.exe talk2coding.py --list-devices
.\.venv\Scripts\python.exe talk2coding.py --help
```

`--list-devices` 显示当前可用的输入设备编号。若麦克风编号为 3，并希望用 F8 录音，可以这样启动。把 `3` 换成自己设备的编号。`--key` 支持 F1–F12，省略则默认 F7。

```powershell
.\.venv\Scripts\python.exe talk2coding.py --device 3 --key F8
```

## 已有模型时从指定目录启动

已有兼容的 CTranslate2 权重时，可指定包含 `model.bin`、`config.json`、`preprocessor_config.json`、`tokenizer.json` 和 `vocabulary.json` 的完整目录。在下面的例子中，把路径换成自己实际的目录。

```powershell
.\.venv\Scripts\python.exe talk2coding.py --model-dir "D:\models\faster-whisper-large-v3-turbo"
```

## 首次运行排错

| 现象 | 检查方法 |
| --- | --- |
| `git` 或 `python` 无法识别，或者 Python 版本不同 | 安装第 1 步要求的 Windows 版本，重新打开终端，再检查版本和架构 |
| 找不到 `requirements.txt` 或 `talk2coding.py` | 返回克隆后的 `talk2coding` 目录，用 `Test-Path -LiteralPath .\talk2coding.py` 确认 |
| 找不到 `.venv\Scripts\python.exe` 或提示「无法载入 Whisper」 | 执行第 3 步。切换过本项目版本时，可以对已有 `.venv` 重新运行安装命令，然后运行 `--check` |
| 权重下载提示 `WinError 10054` 或 `Retrying` | 连接已重置。若程序正在重试，等当前进程继续。一次运行一个下载进程，若最终失败，再重跑 `--prepare-model`。完整缓存可以重用，未完成的文件可能重新下载 |
| 下载界面显示 `HF_TOKEN` 提示 | 匿名下载公开 Whisper 权重时可继续等待。DeepSeek API Key 保存在 `DEEPSEEK_API_KEY` |
| 麦克风不可用或 F7 被其他快捷键占用 | 检查 Windows 麦克风权限，用 `--list-devices` 找到实际设备，再用 `--device` 或 `--key F8` 启动 |
| Enter 提示设置 `DEEPSEEK_API_KEY`，或返回 HTTP 401 | 检查 `.env` 的文件名和密钥是否完整。用 `Test-Path Env:DEEPSEEK_API_KEY` 检查当前进程是否有同名覆盖值，命令仅显示 True 或 False |
| DeepSeek 返回 HTTP 402 | 在 DeepSeek 开放平台检查 API 账户余额。处理之后按 R 重试最近一次提交 |
| DeepSeek 返回 HTTP 404、429 或超时 | 404 时核对 `DEEPSEEK_BASE_URL` 和 `MODEL_NAME`。429 或超时后可稍等，再按 R 手动重试 |

API 返回码的完整说明见 [DeepSeek 官方错误码](https://api-docs.deepseek.com/zh-cn/quick_start/error_codes/)。

重定向文件和管道的标准输出及错误使用 UTF-8。Windows PowerShell 5.1 接收管道时，可在当前 PowerShell 会话设置 `[Console]::OutputEncoding = [Text.Encoding]::UTF8`。

## 开发环境与检查命令

本机验证使用 Windows 11 x64、CPython 3.13.2 和项目 `.venv`。直接依赖为 `sounddevice 0.5.6`、`faster-whisper 1.2.1` 和 `openai 3.57.0`。PyAV 固定 18.1.1，避免 PyAV 19 删除 `metadata_errors` 后与 faster-whisper 1.2.1 的 WAV 解码冲突。GPU 推理待验证。

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m compileall -q talk2coding.py
.\.venv\Scripts\python.exe talk2coding.py --check
.\.venv\Scripts\python.exe scripts/sync_instructions.py --check
git diff --check
```

Windows CI 运行依赖、编译、内存 WAV 解码、预览和中文整理检查及 `--check`。内联检查覆盖累积文字、窄终端换行、空白或失败任务、简体转换、过滤西里尔字母、逗号、问号、否定、数字、文件名和带引号的原文。检查无需交互终端、录音、Whisper 权重或付费 API。

## 证据与待验证项

首次使用指南通过了公开仓库克隆、创建项目虚拟环境和复制 `.env.example` 的验证。本机已有环境通过 `pip check` 和 `--check`，`--prepare-model` 使用已有缓存完成离线加载。

切回 Whisper 后，在项目 `.venv` 重新安装 `requirements.txt`，`pip check`、`--check` 和 Windows CI 的内存 WAV 检查均通过。原版权重下载遇到连接重置，按字节区间续传后通过发布方 SHA-256 校验。缓存恢复后，`--prepare-model` 可离线加载模型，普通话合成 WAV 可在本机转写，默认命令在 PowerShell 中进入 F7 待命。[权重校验值](https://huggingface.co/dropbox-dash/faster-whisper-large-v3-turbo/blob/0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf/model.bin)

OpenAI SDK 已安装到项目虚拟环境。已使用 SDK 实例和模拟 HTTP 响应验证请求路径、凭证头、模型名、仅提交当前文字和固定指令，以及 API 错误与截断处理。本机音频设备枚举、默认输入格式检查、F7 Win32 状态查询通过。合成 WAV 解码与重采样、录音回调和热键会话逻辑通过本地检查或模拟测试。

本机 Whisper 权重已完整缓存。使用 Windows 合成普通话做离线 CPU 对照时，旧版在同一段音频中无标点，新版分出四句。两次都把「重试」转录成「重视」，可在提交前用 E 修正。这是一条合成语音记录，用户实际讲话的标点覆盖率仍待抽样。原三个独立测试文件删除前，共运行 23 项验证，涉及快捷键、标题校验、标点、实时预览和模拟请求。

本次用 20.71 秒普通话合成语音在实际 PowerShell 交互终端按原速回放。首次预览约在 3.43 秒出现，最后一版显示四行并保留首句和尾句。预览中仍可能出现重复或混入连读的填充词。同一段的整段转写保留「不要改动配置」，去除独立的填充词，最后一句以问号结束。

逗号和语言更新后，用 16.5 秒普通话夹英文的合成语音复查了 PowerShell 预览。预览和最终结果都将「写入日志文件」连在一起并保留 `PowerShell`。条件句保留了「如果构建失败，就保留日志」的逗号。样本中「里」仍偶尔被听成「例」或「力」。繁体和俄语字母的清理用混合文本和模拟语言检测验证。

详细记录见 [Whisper 语言与逗号整理](tasks/2026-11-28-whisper-language.md)和 [Whisper 累积预览](tasks/2026-11-28-whisper-live-preview.md)。早期记录包括[快捷键、标点和提示词](tasks/2026-11-22-punctuation-and-repeat.md)、[实时转写](tasks/2026-11-22-live-transcript.md)和[录音与 DeepSeek](tasks/2026-11-22-record-and-generate.md)。真实人声、VS Code 焦点切换、准确率和付费 API 请求仍待单独验收。
