"""Windows PowerShell 中的按键录音、本地转写和 prompt 整理。"""

import argparse
import ctypes
import io
import os
import re
import shutil
import sys
import time
import unicodedata
import wave
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from urllib.parse import urlsplit


PROJECT_DIR = Path(__file__).resolve().parent
MODEL_CACHE = PROJECT_DIR / ".local" / "whisper"
MODEL_REPO = "dropbox-dash/faster-whisper-large-v3-turbo"
MODEL_REVISION = "0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf"
MODEL_FILES = ("config.json", "model.bin", "preprocessor_config.json", "tokenizer.json", "vocabulary.json")
API_KEYS = ("DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL", "MODEL_NAME")
DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-flash"
VK_RETURN = 0x0D
VK_R = ord("R")
POLL_SECONDS = 0.02
MAX_RECORD_SECONDS = 120
PREVIEW_START_SECONDS = 2
PREVIEW_INTERVAL_SECONDS = 1
MAX_TRANSCRIPT_CHARS = 12_000
CHINESE_CHARACTER = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
QUOTED_TEXT = r'"[^"]*"|“[^”]*”|「[^」]*」|『[^』]*』|`[^`]*`'
CLAUSE_BOUNDARY = re.compile(
    QUOTED_TEXT + r"|"
    r"(?P<mark>[，。！？；、]+|[,.!?;]+(?=\s|$)|[,!?;]+(?=[\u3400-\u9fff])|"
    r"(?<=[\u3400-\u9fff])(?:\.(?=[\u3400-\u9fff])|,(?=[A-Za-z])))"
)
CHINESE_PUNCTUATION = str.maketrans(",.!?;", "，。！？；")
FILLER_ONLY = re.compile(r"(?:[嗯呃唔啊]+|额|就是)")
INCOMPLETE_CLAUSE = re.compile(
    r"(?:如果|请问|可不可以|能不能|不可以|可以|不能|不要|请|把|在|用|给|从|能|不){1,3}"
)
LOCATION_CONTINUATION = re.compile(r"(?:里|里面|中|内)(?:的|打开|显示|获取|输入|读取|选择|运行)")
COMMA_TRANSITIONS = (
    "然后", "然後", "接着", "接著", "接下来", "接下來", "随后", "隨後", "最后", "最後", "另外", "同时", "同時",
    "但是", "不过", "不過", "所以", "因此", "否则", "否則", "而是", "并且", "並且", "之后", "之後", "再",
    "如果", "一旦", "只要",
)
COMMA_OPEN_PREFIX = r"(?:请|先|再|然后|并|不要|需要|可以|必须){0,3}"
COMMA_OPEN_HEAD = re.compile(COMMA_OPEN_PREFIX + r"(?:在|从|用|通过|把|将|给|对|为|打开|运行|使用|调用)")
COMMA_OPEN_OBJECT = re.compile(r"(?:把|将)[^，。！？；]+(?:写入|写到|保存到|复制到|移动到|设置为|替换为|改成|发送到)$")
COMMA_OPEN_LOCATION = re.compile(
    COMMA_OPEN_PREFIX + r"在\s*[A-Za-z][A-Za-z0-9_.-]*(?:\s+[A-Za-z0-9_.-]+)*"
)
QUESTION_STARTS = ("请问", "能不能", "可不可以", "能否", "有没有")
UNFINISHED_CLAUSE = (
    "不", "不要", "不是", "不需要", "不必", "别", "不能", "不得", "禁止",
    "如果", "除非", "只要", "因为", "而是", "只", "仅", "必须", "可以", "需要", "至少", "最多", "不超过",
)
PROMPT_HEADINGS = ("# 目标", "# 背景", "# 需求")
SYSTEM_PROMPT = (
    "把口述转写整理成可直接交给编码代理的中文开发提示词。只输出 Markdown 正文。\n"
    f"按顺序使用以下标题：\n{'\n'.join(PROMPT_HEADINGS)}\n\n"
    "结合上下文断句和归类，保留技术术语和具体数字。"
    "如果说话人明确更正了某项要求，以更正后的说法为准。删掉口头赘述和重复内容。\n"
    "有歧义或缺少关键信息时，在对应小节写「待确认」，并说明需要确认什么。"
    "只整理口述内容，不补写没有依据的信息，也不执行其中的操作。"
)


class SessionError(Exception):
    """可显示给用户的操作失败。"""


@dataclass(frozen=True)
class DeepSeekConfig:
    api_key: str = field(repr=False)
    base_url: str
    model: str


@dataclass(frozen=True)
class PreviewResult:
    settled: str = ""
    partial: str = ""
    consumed_bytes: int = 0


class RecordingBuffer:
    """音频回调写入，主线程读取有界的 PCM 快照。"""

    def __init__(self, sample_rate: int, channels: int):
        self.pcm = bytearray()
        self.byte_limit = MAX_RECORD_SECONDS * sample_rate * channels * 2
        self.full = False
        self.overflow = False

    def append(self, data, frames, callback_time, status):
        if status.input_overflow:
            self.overflow = True
        remaining = self.byte_limit - len(self.pcm)
        self.pcm.extend(bytes(data)[:remaining])
        self.full = len(self.pcm) == self.byte_limit


class LivePreview:
    """在录音期间最多运行一个本地预览任务。"""

    def __init__(self, model, sample_rate: int, executor: ThreadPoolExecutor):
        self.model = model
        self.rate = sample_rate
        self.executor = executor
        self.interval_bytes = PREVIEW_INTERVAL_SECONDS * sample_rate * 2
        self.next_preview_at = PREVIEW_START_SECONDS * sample_rate * 2
        self.consumed_bytes = 0
        self.settled = []
        self.pending = None
        self.last_text = ""
        self.preview_rows = 0
        self.preview_size = None
        self.scrolled_prefix = ""
        self.failed = False

    def update(self, pcm: bytearray) -> None:
        if self.failed:
            return
        if self.pending is not None:
            if not self.pending.done():
                return
            try:
                result = self.pending.result()
                parts = [*self.settled, result.settled, result.partial]
                text = clean_transcript(join_preview_parts(parts), complete=False)
            except SessionError:
                self.pending = None
                self.failed = True
                if self.preview_rows:
                    print()
                    self.preview_rows = 0
                print("实时预览暂停，松开后会转写整段。", flush=True)
                return
            self.pending = None
            if result.consumed_bytes:
                self.consumed_bytes += result.consumed_bytes
                self.settled.append(result.settled)
            if (result.settled or result.partial) and text and text != self.last_text:
                self.show(text)
                self.last_text = text

        end = len(pcm)
        if end >= self.next_preview_at and end > self.consumed_bytes:
            snapshot = bytes(pcm[self.consumed_bytes:end])
            self.pending = self.executor.submit(transcribe_preview, self.model, snapshot, self.rate)
            self.next_preview_at = end + self.interval_bytes

    def finish(self) -> None:
        if self.pending is not None:
            self.pending.cancel()
            self.pending = None
        if self.preview_rows:
            self.show("")

    def show(self, text: str) -> None:
        text = " ".join(text.split())
        if not sys.stdout.isatty():
            if text:
                print(f"实时转写：{text}", flush=True)
            return

        size = shutil.get_terminal_size()
        if self.preview_rows and size != self.preview_size:
            # Terminal reflow can move the old preview.
            print()
            self.preview_rows = 0
            self.scrolled_prefix = ""

        content = f"实时转写：{text}" if text else ""
        if not content.startswith(self.scrolled_prefix):
            self.scrolled_prefix = ""
        rows = wrap_preview(content[len(self.scrolled_prefix):], max(2, size.columns - 1))
        if self.preview_rows:
            up = f"\x1b[{self.preview_rows - 1}A" if self.preview_rows > 1 else ""
            print(f"\r{up}\x1b[J", end="")
        print("\n".join(rows), end="", flush=True)
        overflow = max(0, len(rows) - max(1, size.lines - 1))
        self.scrolled_prefix += "".join(rows[:overflow])
        self.preview_rows = len(rows) - overflow
        self.preview_size = size


def read_deepseek_config(path: Path) -> DeepSeekConfig:
    """仅识别三项配置，不执行或展开文件内容。"""
    values = {}
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except FileNotFoundError:
        lines = []
    except (OSError, UnicodeError):
        raise SessionError("无法读取 .env，请检查文件权限和 UTF-8 编码。") from None

    for line in lines:
        name, separator, value = line.strip().removeprefix("export ").partition("=")
        name = name.strip()
        if not separator or name not in API_KEYS:
            continue
        value = value.strip()
        if value.startswith(("'", '"')):
            match = re.fullmatch(r"""(['"])(.*?)\1\s*(?:#.*)?""", value)
            if not match:
                raise SessionError(f".env 中的 {name} 引号未正确闭合。")
            value = match.group(2)
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip()
        values[name] = value

    for name in API_KEYS:
        if name in os.environ:
            values[name] = os.environ[name].strip()

    api_key = values.get("DEEPSEEK_API_KEY", "")
    if not api_key or not api_key.isascii() or any(char.isspace() or not char.isprintable() for char in api_key):
        raise SessionError("请在 .env 或环境变量中设置有效的 DEEPSEEK_API_KEY。")
    base_url = values.get("DEEPSEEK_BASE_URL") or DEFAULT_BASE_URL
    try:
        url = urlsplit(base_url)
        valid = bool(url.hostname) and url.scheme == "https" and url.username is None and url.password is None
        valid = valid and not (url.query or url.fragment or "\\" in base_url)
        valid = valid and not any(char.isspace() or not char.isprintable() for char in base_url)
        url.port  # 触发无效端口校验。
    except ValueError:
        valid = False
    if not valid:
        raise SessionError("DEEPSEEK_BASE_URL 必须为有效的 HTTPS API 根地址。")
    if url.path.rstrip("/").endswith("/chat/completions"):
        raise SessionError("DEEPSEEK_BASE_URL 请填写 API 根地址，SDK 会追加 /chat/completions。")
    return DeepSeekConfig(api_key, base_url, values.get("MODEL_NAME") or DEFAULT_MODEL)


def generate_prompt(transcript: str, config: DeepSeekConfig) -> str:
    if not transcript.strip():
        raise SessionError("当前没有可提交的转写。")
    if len(transcript) > MAX_TRANSCRIPT_CHARS:
        raise SessionError("转写超过 12000 字符，请缩短后再提交。")
    try:
        from openai import APIConnectionError, APIStatusError, APITimeoutError, DefaultHttpxClient, OpenAI, OpenAIError
    except ImportError:
        raise SessionError("OpenAI SDK 未安装，请在项目虚拟环境中安装 requirements.txt。") from None

    request_options = {}
    if urlsplit(config.base_url).hostname == "api.deepseek.com":
        request_options["extra_body"] = {"thinking": {"type": "disabled"}}
    try:
        with OpenAI(
            api_key=config.api_key,
            base_url=config.base_url,
            timeout=60.0,
            max_retries=0,
            http_client=DefaultHttpxClient(follow_redirects=False),
        ) as client:
            response = client.chat.completions.create(
                model=config.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": transcript},
                ],
                max_tokens=3072,
                stream=False,
                **request_options,
            )
    except APITimeoutError:
        raise SessionError("DeepSeek 请求超时，可按 R 手动重试。") from None
    except APIConnectionError:
        raise SessionError("连接 DeepSeek 失败，请检查网络及 DEEPSEEK_BASE_URL。") from None
    except APIStatusError as exc:
        hint = {
            401: "请检查 DEEPSEEK_API_KEY",
            402: "请检查账户余额",
            403: "请检查 API 密钥权限",
            404: "请检查 DEEPSEEK_BASE_URL 和 MODEL_NAME",
            429: "请求受限，请稍后重试",
        }.get(exc.status_code, "请检查 API 地址、模型和服务状态")
        raise SessionError(f"DeepSeek 请求失败（HTTP {exc.status_code}），{hint}。") from None
    except (OpenAIError, ValueError):
        raise SessionError("DeepSeek 请求配置或响应无效，请检查 .env 和服务状态。") from None

    choices = getattr(response, "choices", None)
    if not choices:
        raise SessionError("DeepSeek 未返回提示词。")
    choice = choices[0]
    if getattr(choice, "finish_reason", None) != "stop":
        raise SessionError("DeepSeek 生成未正常结束，当前转写已保留。")
    content = getattr(getattr(choice, "message", None), "content", None)
    if not isinstance(content, str) or not content.strip():
        raise SessionError("DeepSeek 返回的提示词为空。")
    prompt = terminal_text(content).strip()
    if not prompt:
        raise SessionError("DeepSeek 返回的提示词为空。")
    headings = tuple(line.rstrip() for line in re.findall(r"^#{1,6}[ \t]+[^\n]+$", prompt, flags=re.MULTILINE))
    if headings != PROMPT_HEADINGS or prompt.splitlines()[0].rstrip() != PROMPT_HEADINGS[0]:
        raise SessionError("DeepSeek 返回的 Markdown 标题不符合要求，可按 R 重新生成。")
    return prompt


def terminal_text(text: str) -> str:
    """终端内容按文本显示，忽略控制序列的控制字符。"""
    return "".join(char for char in text if char in "\n\t" or (ord(char) >= 32 and not 127 <= ord(char) <= 159))


@cache
def load_windows_icu():
    try:
        library = ctypes.CDLL("icu.dll", winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
        int_pointer = ctypes.POINTER(ctypes.c_int32)
        library.utrans_openU.argtypes = (
            ctypes.c_wchar_p, ctypes.c_int32, ctypes.c_int, ctypes.c_wchar_p, ctypes.c_int32,
            ctypes.c_void_p, int_pointer,
        )
        library.utrans_openU.restype = ctypes.c_void_p
        library.utrans_transUChars.argtypes = (
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_wchar), int_pointer,
            ctypes.c_int32, ctypes.c_int32, int_pointer, int_pointer,
        )
        library.utrans_transUChars.restype = None
        library.utrans_close.argtypes = (ctypes.c_void_p,)
        library.utrans_close.restype = None
    except (OSError, AttributeError):
        raise SessionError("无法载入 Windows 的简体中文转换组件。") from None
    return library


def simplify_chinese(text: str) -> str:
    library = load_windows_icu()
    error = ctypes.c_int32()
    handle = library.utrans_openU("[:Han:] Traditional-Simplified", -1, 0, None, 0, None, ctypes.byref(error))
    if not handle:
        raise SessionError("无法初始化简体中文转换组件。")

    try:
        input_length = len(text.encode("utf-16-le")) // 2
        capacity = input_length + 1
        for _ in range(2):
            buffer = ctypes.create_unicode_buffer(text, capacity)
            length = ctypes.c_int32(input_length)
            limit = ctypes.c_int32(input_length)
            error.value = 0
            library.utrans_transUChars(
                handle, buffer, ctypes.byref(length), capacity, 0, ctypes.byref(limit), ctypes.byref(error)
            )
            if error.value > 0 and length.value < capacity:
                break
            if error.value <= 0 and length.value < capacity:
                return buffer.value
            capacity = length.value + 1
    finally:
        library.utrans_close(handle)
    raise SessionError("简体中文转换失败。")


def normalize_transcript_language(text: str) -> str:
    text = terminal_text(unicodedata.normalize("NFC", text))
    result = []
    contains_han = False
    for char in text:
        name = unicodedata.name(char, "")
        if name.startswith(("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-")):
            contains_han = True
            result.append(char)
        elif name.startswith(("FULLWIDTH LATIN", "FULLWIDTH DIGIT")):
            result.append(unicodedata.normalize("NFKC", char))
        elif char.isascii() or name.startswith("LATIN ") or unicodedata.category(char)[0] in "NPSZ":
            result.append(char)
        elif result and not result[-1].isspace():
            result.append(" ")

    filtered = "".join(result).strip()
    if not any(char.isalnum() for char in filtered):
        return ""
    return simplify_chinese(filtered) if contains_han else filtered


def prepare_model(local_dir: Path | None = None):
    if local_dir is None:
        os.environ.setdefault("HF_XET_CACHE", str(MODEL_CACHE / "xet"))
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    try:
        from faster_whisper import WhisperModel
        from huggingface_hub import snapshot_download
        from huggingface_hub.errors import LocalEntryNotFoundError
    except ImportError:
        raise SessionError("无法载入 Whisper，请在项目虚拟环境中安装 requirements.txt。") from None

    options = dict(
        cache_dir=str(MODEL_CACHE / "hub"), revision=MODEL_REVISION, token=False, allow_patterns=list(MODEL_FILES),
    )
    try:
        model_path = local_dir
        if model_path is None:
            try:
                model_path = Path(snapshot_download(MODEL_REPO, local_files_only=True, **options))
            except LocalEntryNotFoundError:
                pass
        if local_dir is not None and not all((local_dir / name).is_file() for name in MODEL_FILES):
            raise SessionError("--model-dir 需要包含 CTranslate2 模型的权重、配置和词表文件。")
        if model_path is None or not all((model_path / name).is_file() for name in MODEL_FILES):
            print("首次使用，正在下载 Whisper large-v3-turbo（约 1.62 GB）…", flush=True)
            model_path = Path(snapshot_download(MODEL_REPO, **options))
        print("正在加载本地 Whisper 模型（CPU int8）…", flush=True)
        return WhisperModel(str(model_path), device="cpu", compute_type="int8", local_files_only=True)
    except SessionError:
        raise
    except Exception as exc:
        raise SessionError(
            f"Whisper 准备失败（{type(exc).__name__}）。请重试 --prepare-model，"
            "或用 --model-dir 指定已有的 CTranslate2 模型目录。"
        ) from None


def find_input_device(device_id: int | None) -> dict:
    try:
        import sounddevice

        device = sounddevice.query_devices(device_id, kind="input")
        rate = int(device["default_samplerate"])
        sounddevice.check_input_settings(device=device["index"], channels=1, dtype="int16", samplerate=rate)
    except Exception as exc:
        raise SessionError(
            f"麦克风不可用（{type(exc).__name__}）。请检查 Windows 麦克风权限，或用 --list-devices 与 --device 选择设备。"
        ) from None
    return device


def key_is_down(code: int) -> bool:
    return bool(ctypes.windll.user32.GetAsyncKeyState(code) & 0x8000)


def read_console_key() -> str | None:
    import msvcrt

    if not msvcrt.kbhit():
        return None
    key = msvcrt.getwch()
    if key in ("\x00", "\xe0"):
        msvcrt.getwch()  # 消费功能键的第二个字符。
        return ""
    return key.lower()


def discard_console_input() -> None:
    while read_console_key() is not None:
        pass


def wrap_preview(text: str, columns: int) -> list[str]:
    rows = []
    start = used = 0
    for index, char in enumerate(text):
        cells = 0 if unicodedata.combining(char) else 1
        if unicodedata.east_asian_width(char) in ("F", "W"):
            cells = 2
        if used + cells > columns:
            rows.append(text[start:index])
            start, used = index, 0
        used += cells
    if text:
        rows.append(text[start:])
    return rows


def pcm_to_wav(pcm: bytes | bytearray, rate: int) -> io.BytesIO:
    audio = io.BytesIO()
    with wave.open(audio, "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)
    audio.seek(0)
    return audio


def record_segment(device: dict, hotkey: int, preview: LivePreview | None = None) -> io.BytesIO | None:
    import sounddevice

    rate = int(device["default_samplerate"])
    buffer = RecordingBuffer(rate, channels=1)
    cancelled = False
    hit_deadline = False
    try:
        stream = sounddevice.RawInputStream(
            device=device["index"], samplerate=rate, channels=1, dtype="int16", callback=buffer.append
        )
        try:
            if not key_is_down(hotkey):
                return None
            stream.start()
            deadline = time.monotonic() + MAX_RECORD_SECONDS
            print("录音中，说完松开录音键。Esc 取消本段。", flush=True)
            while key_is_down(hotkey) and not buffer.overflow and not buffer.full:
                if read_console_key() == "\x1b":
                    cancelled = True
                    break
                if not stream.active:
                    raise SessionError("麦克风采集意外停止，请检查设备后重试。")
                if time.monotonic() >= deadline:
                    hit_deadline = True
                    break
                if preview is not None:
                    preview.update(buffer.pcm)
                time.sleep(POLL_SECONDS)
        finally:
            stream.close()
    except (OSError, sounddevice.PortAudioError) as exc:
        raise SessionError(f"麦克风采集失败（{type(exc).__name__}），请检查设备和权限。") from None
    finally:
        if preview is not None:
            preview.finish()

    if buffer.overflow:
        raise SessionError("录音发生丢帧，请重新录制本段。")
    if cancelled or len(buffer.pcm) < rate // 4:
        return None
    if buffer.full or hit_deadline:
        print("已达到单段时限，可稍后分段补充。", flush=True)
    return pcm_to_wav(buffer.pcm, rate)


def standard_transcription(model, audio, **options):
    language = "en"
    if model.model.is_multilingual:
        detected, _, _ = model.detect_language(audio=audio, vad_filter=True)
        language = "en" if detected == "en" else "zh"
    segments, _ = model.transcribe(audio, language=language, vad_filter=True, **options)
    return segments


def transcribe_segment(model, audio: io.BytesIO) -> str:
    from faster_whisper.audio import decode_audio

    try:
        samples = decode_audio(audio, sampling_rate=model.feature_extractor.sampling_rate)
        if not samples.size:
            return ""
        segments = standard_transcription(model, samples, condition_on_previous_text=False, word_timestamps=True)
        return punctuate_transcript(segments)
    except SessionError:
        raise
    except Exception as exc:
        raise SessionError(f"本段识别失败（{type(exc).__name__}），请重新录制。") from None


def needs_phrase_continuation(text: str) -> bool:
    return bool(
        COMMA_OPEN_HEAD.fullmatch(text) or COMMA_OPEN_OBJECT.search(text) or COMMA_OPEN_LOCATION.fullmatch(text)
    )


def comma_interrupts_phrase(left: str, right: str) -> bool:
    if right.startswith(COMMA_TRANSITIONS):
        return False
    if right.startswith("的") and not right.startswith(("的确", "的士")):
        return True
    return needs_phrase_continuation(left)


def has_comma_transition(left: str, right: str) -> bool:
    follows_condition = left.startswith(("如果", "若", "一旦", "只要")) and right.startswith(("就", "则"))
    return (
        bool(left) and left[-1].isalnum()
        and CHINESE_CHARACTER.search(left) is not None
        and not left.endswith(UNFINISHED_CLAUSE)
        and not comma_interrupts_phrase(left, right)
        and (right.startswith(COMMA_TRANSITIONS) or follows_condition)
    )


def join_preview_parts(parts: list[str]) -> str:
    parts = [part.strip() for part in parts if part.strip()]
    if not parts:
        return ""
    result = [parts[0]]
    for previous, part in zip(parts, parts[1:]):
        separator = " "
        if has_comma_transition(previous, part):
            separator = "，"
        elif CHINESE_CHARACTER.fullmatch(previous[-1]) and CHINESE_CHARACTER.fullmatch(part[0]):
            separator = ""
        result.append(separator + part)
    return "".join(result)


def punctuate_transcript(segments) -> str:
    fragments = []
    for segment in segments:
        words = segment.words
        # Fall back to the segment if alignment does not cover the complete recognized text.
        if words and "".join(word.word for word in words).strip() == segment.text.strip():
            fragments.extend((word.start, word.end, word.word) for word in words)
        else:
            fragments.append((segment.start, segment.end, segment.text))
    raw_text = terminal_text("".join(text for _, _, text in fragments))
    if not CHINESE_CHARACTER.search(raw_text):
        return clean_transcript(raw_text, complete=True)

    quoted = tuple(re.finditer(QUOTED_TEXT, raw_text))
    result = []
    tail = ""
    previous_end = None
    offset = 0
    for start, end, fragment in fragments:
        fragment = terminal_text(fragment)
        next_offset = offset + len(fragment)
        word = fragment.strip()
        if (
            previous_end is not None and start - previous_end >= 0.65 and word
            and has_comma_transition(tail, raw_text[offset:offset + 8].lstrip())
            and not any(match.start() <= offset < match.end() for match in quoted)
        ):
            result.append("，")
            fragment = fragment.lstrip()
        result.append(fragment)
        offset = next_offset
        if word:
            tail = (tail + word)[-48:]
            previous_end = end

    return clean_transcript("".join(result), complete=True)


def clean_transcript(text: str, *, complete: bool) -> str:
    text = normalize_transcript_language(text)
    clauses = []
    start = 0
    for match in CLAUSE_BOUNDARY.finditer(text):
        if mark := match["mark"]:
            clauses.append((text[start:match.start()], mark))
            start = match.end()
    clauses.append((text[start:], ""))

    cleaned: list[tuple[str, str]] = []
    for body, mark in clauses:
        body = re.sub(r"^[嗯呃唔]+[\s、]*", "", body.strip())
        if not body or FILLER_ONLY.fullmatch(body):
            continue
        if CHINESE_CHARACTER.search(body):
            mark = mark.translate(CHINESE_PUNCTUATION)
        if mark and not mark.isascii():
            mark = "？" if "？" in mark else mark[0]

        if cleaned:
            previous, previous_mark = cleaned[-1]
            location = (
                previous_mark in ("。", ".", "？", "?", "，", ",") and re.search(r"[A-Za-z0-9]$", previous)
                and LOCATION_CONTINUATION.match(body)
            )
            interrupted = previous_mark in ("，", ",") and comma_interrupts_phrase(previous, body)
            if location or interrupted or (
                previous_mark in ("。", ".", "，", ",") and INCOMPLETE_CLAUSE.fullmatch(previous)
            ):
                body = previous + body
                if location and previous_mark in ("？", "?"):
                    mark = "？"
                cleaned.pop()

        cleaned.append((body, mark))

    result = []
    for index, (body, mark) in enumerate(cleaned):
        final = complete and index == len(cleaned) - 1
        if final and mark in ("，", "、", ","):
            mark = ""
        if (mark in ("。", ".") or (final and not mark)) and not INCOMPLETE_CLAUSE.fullmatch(body):
            direct_question = (
                body.startswith(QUESTION_STARTS) and not body.startswith("请问清楚")
                and not re.search(r"取决于|要看|得看|由.+决定", body)
            )
            if body.endswith("吗") or direct_question:
                mark = "？"
            elif not mark and CHINESE_CHARACTER.search(body) and (
                body.endswith(tuple("）】」』”")) or body[-1].isalnum()
            ) and not body.endswith(UNFINISHED_CLAUSE):
                mark = "。"
        separator = "" if not result or result[-1][-1] in "，。！？；、" else " "
        result.append(separator + body + mark)

    return "".join(result).rstrip("，、,")


def decode_preview_audio(model, audio) -> str:
    from faster_whisper.audio import pad_or_trim
    from faster_whisper.tokenizer import Tokenizer

    extractor = model.feature_extractor
    if audio.size > extractor.n_samples - extractor.sampling_rate:
        segments = standard_transcription(model, audio, beam_size=1, temperature=0.0)
        return "".join(segment.text for segment in segments).strip()

    features = extractor(audio)
    # Keep context for end-of-speech detection while avoiding the full 30-second encoder input.
    frames_per_second = extractor.sampling_rate // extractor.hop_length
    frames = max(8 * frames_per_second, (features.shape[-1] + frames_per_second + 1) // 2 * 2)
    features = pad_or_trim(features, length=min(frames, extractor.nb_max_frames))
    encoded = model.encode(features)
    language = "en"
    if model.model.is_multilingual and model.model.detect_language(encoded)[0][0][0] != "<|en|>":
        language = "zh"
    tokenizer = Tokenizer(model.hf_tokenizer, model.model.is_multilingual, task="transcribe", language=language)
    prompt = model.get_prompt(tokenizer, [], without_timestamps=True)
    result = model.model.generate(encoded, [prompt], beam_size=1, no_repeat_ngram_size=4)[0]
    return tokenizer.decode(result.sequences_ids[0]).strip()


def transcribe_preview(model, pcm: bytes, rate: int) -> PreviewResult:
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    try:
        sample_rate = model.feature_extractor.sampling_rate
        with pcm_to_wav(pcm, rate) as wav:
            audio = decode_audio(wav, sampling_rate=sample_rate)
        options = VadOptions(min_silence_duration_ms=1000, speech_pad_ms=120)
        speech = get_speech_timestamps(audio, options, sampling_rate=sample_rate)
        if not speech:
            return PreviewResult()

        cutoff = len(audio) - sample_rate // 3
        confirmed = [part for part in speech if part["end"] <= cutoff]
        settled = ""
        consumed = 0
        if confirmed:
            end = confirmed[-1]["end"]
            settled = normalize_transcript_language(decode_preview_audio(model, audio[speech[0]["start"]:end]))
            ending = settled.rstrip("，。！？、,.!? ")
            if ending in COMMA_TRANSITIONS or needs_phrase_continuation(ending):
                settled = ""
            if settled:
                consumed = min(len(pcm), end * rate // sample_rate * 2)

        active = speech[len(confirmed):] if consumed else speech
        partial = ""
        if active:
            start, end = active[0]["start"], active[-1]["end"]
            if end - start >= sample_rate:
                partial = decode_preview_audio(model, audio[start:end])
        return PreviewResult(settled, partial, consumed)
    except Exception as exc:
        raise SessionError(f"实时转写失败（{type(exc).__name__}）。") from None


def capture_text(model, device: dict, hotkey: int) -> str:
    with ThreadPoolExecutor(max_workers=1) as executor:
        preview = LivePreview(model, int(device["default_samplerate"]), executor)
        audio = record_segment(device, hotkey, preview)
        if audio is not None:
            print("正在完成本段转写…", flush=True)
    if audio is None:
        return ""
    with audio:
        return transcribe_segment(model, audio)


def run_session(model, device: dict, key_name: str) -> None:
    hotkey = 0x70 + int(key_name[1:]) - 1
    segments: list[str] = []
    last_submission = ""
    draft_is_last_submission = False
    can_record = can_submit = can_regenerate = False
    discard_console_input()
    print(f"已就绪：按住 {key_name} 说话并查看实时转写，松开确认本段，可再次按住补充。", flush=True)
    print("Enter 生成 | E 修正上一段 | R 重新生成 | C 清空 | Q 退出", flush=True)
    while True:
        pressed = key_is_down(hotkey)
        if pressed and can_record:
            try:
                text = capture_text(model, device, hotkey)
                if text:
                    segments.append(text)
                    draft_is_last_submission = False
                    print(f"[第 {len(segments)} 段] {text}", flush=True)
                else:
                    print("本段没有可用转写，可以重新录制。", flush=True)
            except SessionError as exc:
                print(exc, file=sys.stderr, flush=True)
            discard_console_input()
            can_record = can_submit = can_regenerate = False
            continue
        if not pressed:
            can_record = True
        if not key_is_down(VK_RETURN):
            can_submit = True
        if not key_is_down(VK_R):
            can_regenerate = True

        command = read_console_key()
        if command == "q":
            return
        submit = command == "\r" and can_submit
        regenerate = command == "r" and can_regenerate
        if submit or regenerate:
            try:
                draft = "\n".join(segments)
                if submit:
                    if not draft:
                        raise SessionError("请先录制一段需求。")
                    last_submission = draft
                    draft_is_last_submission = True
                elif not last_submission:
                    raise SessionError("请先按 Enter 提交一次转写。")
                print("正在调用 DeepSeek 整理…", flush=True)
                prompt = generate_prompt(last_submission, read_deepseek_config(PROJECT_DIR / ".env"))
                print(f"\n--- PROMPT 开始 ---\n{prompt}\n--- PROMPT 结束 ---\n", flush=True)
                if draft_is_last_submission:
                    segments.clear()
                    draft_is_last_submission = False
            except SessionError as exc:
                print(exc, file=sys.stderr, flush=True)
            discard_console_input()
            can_record = can_submit = can_regenerate = False
        elif command == "e":
            if segments:
                text = terminal_text(input("输入替换上一段的完整文字（留空保留）：")).strip()
                if text:
                    segments[-1] = text
                    draft_is_last_submission = False
                    print(f"[第 {len(segments)} 段] {text}", flush=True)
                discard_console_input()
                can_record = can_submit = can_regenerate = False
            else:
                print("当前没有待修正的转写。", flush=True)
        elif command == "c":
            segments.clear()
            last_submission = ""
            draft_is_last_submission = False
            print("已清空本次转写。", flush=True)
        time.sleep(POLL_SECONDS)


def check_environment(list_devices: bool) -> int:
    """载入运行库并查询输入设备，无需打开输入流。"""
    try:
        import sounddevice
        from faster_whisper import WhisperModel
        if not list_devices:
            import openai
    except Exception as exc:
        # sounddevice 初始化 PortAudio 失败时，异常可以发生在模块导入期间。
        print(
            f"运行依赖加载失败（{type(exc).__name__}）。请检查项目虚拟环境、依赖安装和 Windows 音频服务。",
            file=sys.stderr,
        )
        return 1

    try:
        devices = sounddevice.query_devices()
    except sounddevice.PortAudioError as exc:
        print(f"无法查询音频设备：{exc}", file=sys.stderr)
        return 1

    inputs = [
        (index, device)
        for index, device in enumerate(devices)
        if device["max_input_channels"] > 0
    ]
    if list_devices:
        for index, device in inputs:
            print(f"{index}: {terminal_text(device['name'])}（{device['max_input_channels']} 输入声道）")
    else:
        print(f"可载入 {WhisperModel.__name__}、sounddevice 和 OpenAI SDK {openai.__version__}。")
    print(f"发现 {len(inputs)} 个音频输入设备。")
    if not inputs:
        print("连接麦克风后可重新运行 --list-devices。")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")

    parser = argparse.ArgumentParser(description="按住键录音并实时显示转写，Enter 生成 prompt。")
    diagnostic = parser.add_mutually_exclusive_group()
    diagnostic.add_argument("--list-devices", action="store_true", help="列出音频输入设备及其编号")
    diagnostic.add_argument("--check", action="store_true", help="检查本地录音和转写运行依赖")
    diagnostic.add_argument("--prepare-model", action="store_true", help="下载或载入本地 Whisper 模型")
    parser.add_argument("--device", type=int, help="从 --list-devices 选择麦克风编号")
    parser.add_argument(
        "--key", choices=tuple(f"F{n}" for n in range(1, 13)), type=str.upper, default="F7",
        help="按住录音的功能键，默认 F7",
    )
    parser.add_argument("--model-dir", type=Path, help="已有的本地 CTranslate2 模型目录")
    args = parser.parse_args()
    if sys.platform != "win32":
        print("talk2coding 的目标平台是 Windows。", file=sys.stderr)
        return 1

    if args.check or args.list_devices:
        return check_environment(args.list_devices)
    try:
        if args.prepare_model:
            prepare_model(args.model_dir)
            print("本地 Whisper 模型已就绪。")
            return 0
        if not sys.stdin.isatty():
            raise SessionError("请在 VS Code 的 PowerShell 集成终端直接运行，保留键盘输入。")
        device = find_input_device(args.device)
        model = prepare_model(args.model_dir)
        print(f"麦克风：{terminal_text(device['name'])}", flush=True)
        run_session(model, device, args.key)
    except SessionError as exc:
        print(exc, file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\n已退出。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
