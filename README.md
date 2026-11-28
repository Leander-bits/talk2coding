# talk2coding

简体中文 | [English](README.en.md)

在 VS Code 的 PowerShell 中按住 **F7** 口述开发需求，终端会逐步显示本段的 Whisper 转写，文字过长时自动换行。转写使用简体中文和英文词汇。松开后输出整段转写，并整理标点和常见的独立语气词。按 **E** 替换最后一段草稿，按 **Enter** 让 DeepSeek 生成可复制到 Codex 的 prompt，按 **R** 用最近一次提交的文字重新生成。

## Windows 首次运行

准备 Git、64 位 Python 3.13、VS Code 和麦克风。在 PowerShell 中克隆仓库并安装项目依赖。[详细安装说明](docs/DEVELOPMENT.md#首次使用)

```powershell
git clone https://github.com/Leander-bits/talk2coding.git
Set-Location .\talk2coding
python -m venv .venv
.\.venv\Scripts\python.exe -m pip --disable-pip-version-check install --no-cache-dir --only-binary=:all: -r requirements.txt
```

需要生成 prompt 时，创建自己的 DeepSeek API Key，再用模板创建项目根目录的 `.env`。打开文件后，把密钥粘贴到 `DEEPSEEK_API_KEY=` 后面，保留模板中的 API 地址和模型名。只试本地转写时可以跳过这一步。[创建 DeepSeek API Key](https://platform.deepseek.com/api_keys) · [配置模板](.env.example)

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
notepad .env
```

在 VS Code 中打开 `talk2coding` 文件夹，在 PowerShell 终端运行以下命令。第一条会自动下载约 1.62 GB 的公开 Whisper 权重。看到「本地 Whisper 模型已就绪。」后，执行第二条。之后启动会使用已有缓存。

```powershell
.\.venv\Scripts\python.exe talk2coding.py --prepare-model
.\.venv\Scripts\python.exe talk2coding.py
```

看到「已就绪」后按住 **F7** 说话，松开确认转写，按 **Enter** 生成 prompt。[操作步骤及常见报错](docs/DEVELOPMENT.md#首次使用)

## 项目结构

| 路径 | 用途 |
| --- | --- |
| `talk2coding.py` | 终端会话、录音、转写和 DeepSeek 请求 |
| `requirements.txt`、`constraints.txt` | Python 依赖与版本约束 |
| `.github/workflows/` | CI 检查 |
| `docs/` | [需求](docs/PROJECT.md)、[架构](docs/ARCHITECTURE.md)和[验证](docs/DEVELOPMENT.md) |

[MIT 许可证](LICENSE)
