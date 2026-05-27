from __future__ import annotations

import asyncio
import json
from pathlib import Path
import re
from typing import Any
import unicodedata

import chainlit as cl

from agent_core import Agent, save_session_jsonl

SESSION_AGENT_KEY = "agent"
PROJECT_ROOT = Path(__file__).resolve().parent
MAX_TEXT_ATTACHMENT_CHARS = 12000
MAX_UI_STREAM_CHARS = 8000
MAX_UI_RENDER_CHARS = 12000
STREAM_BATCH_MIN_CHARS = 48
TEXT_FILE_SUFFIXES = {
    ".csv",
    ".json",
    ".log",
    ".md",
    ".py",
    ".rst",
    ".sql",
    ".text",
    ".toml",
    ".tsv",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}
TEXT_MIME_TYPES = {
    "application/json",
    "application/javascript",
    "application/xml",
}
PROTECTED_BLOCK_RE = re.compile(
    r"(```[\s\S]*?```|`[^`\n]*`|(?<!\\)\$\$[\s\S]*?(?<!\\)\$\$|(?<!\\)\$[^$\n]+?(?<!\\)\$)"
)
SUPERSCRIPT_PAREN_RE = re.compile(r"([A-Za-z0-9\])}])\^\(([^()\n]+)\)")
SUPERSCRIPT_BRACE_RE = re.compile(r"([A-Za-z0-9\])}])\^\{([^{}\n]+)\}")
SUPERSCRIPT_SIMPLE_RE = re.compile(r"([A-Za-z0-9\])}])\^([a-z0-9+\-]+)")
SUBSCRIPT_PAREN_RE = re.compile(r"([A-Za-z0-9\])}])_\(([^()\n]+)\)")
SUBSCRIPT_BRACE_RE = re.compile(r"([A-Za-z0-9\])}])_\{([^{}\n]+)\}")
SUBSCRIPT_SIMPLE_RE = re.compile(r"([A-Za-z0-9\])}])_([a-z0-9+\-]+)")
FRACTION_RE = re.compile(r"(?<![\w./])(\d+)\s*/\s*(\d+)(?![\w./])")
HEADING_RE = re.compile(r"^(#{1,6})(\S)", re.MULTILINE)
LIST_FIX_RE = re.compile(r"^(\s*(?:[-*+]|\d+\.))(\S)", re.MULTILINE)
LIST_MARKER_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s+", re.MULTILINE)
TABLE_LINE_RE = re.compile(r"^\|.+\|$", re.MULTILINE)
ESCAPED_NEWLINE_RE = re.compile(r"\\[rn]")
CONTROL_CHAR_RE = re.compile(r"[\u0000-\u0008\u000b\u000c\u000e-\u001f]")
JSON_WRAPPER_KEYS = ("content", "message", "text", "output", "response")
STREAM_FLUSH_RE = re.compile(r"[\n。！？!?：:；;，,)]$")


def _message_text_content(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts).strip()
    return str(content or "").strip()


def _sanitize_agent_history(agent: Agent) -> bool:
    cleaned_history = []
    changed = False

    for msg in agent.history:
        msg_type = getattr(msg, "type", "")
        if msg_type != "ai":
            cleaned_history.append(msg)
            continue

        text = _message_text_content(getattr(msg, "content", ""))
        tool_calls = getattr(msg, "tool_calls", None) or []
        if text or tool_calls:
            cleaned_history.append(msg)
            continue

        changed = True

    if not changed:
        return False

    agent.history = cleaned_history
    agent.last_consolidated = min(agent.last_consolidated, len(agent.history))
    agent.session_meta = save_session_jsonl(
        agent.session_path,
        agent.history,
        agent.session_meta,
        agent.last_consolidated,
    )
    return True


def _is_empty_assistant_error(error: Exception) -> bool:
    text = str(error)
    return (
        "assistant 訊息必須有 content 或 tool_calls" in text
        or "assistant message must have content or tool_calls" in text
    )


def _element_attr(element: Any, name: str, default: Any = None) -> Any:
    return getattr(element, name, default)


def _to_project_relative_path(path_str: str) -> str | None:
    try:
        resolved = Path(path_str).resolve()
        return resolved.relative_to(PROJECT_ROOT).as_posix()
    except Exception:
        return None


def _is_image_element(element: Any) -> bool:
    kind = str(_element_attr(element, "type", "") or "").lower()
    mime = str(_element_attr(element, "mime", "") or "").lower()
    return kind == "image" or mime.startswith("image/")


def _is_audio_element(element: Any) -> bool:
    kind = str(_element_attr(element, "type", "") or "").lower()
    mime = str(_element_attr(element, "mime", "") or "").lower()
    return kind == "audio" or mime.startswith("audio/")


def _is_text_attachment(path: Path, mime: str) -> bool:
    lowered_mime = mime.lower()
    return (
        lowered_mime.startswith("text/")
        or lowered_mime in TEXT_MIME_TYPES
        or path.suffix.lower() in TEXT_FILE_SUFFIXES
    )


def _read_text_attachment(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None

    data = path.read_bytes()
    truncated = len(data) > MAX_TEXT_ATTACHMENT_CHARS
    data = data[:MAX_TEXT_ATTACHMENT_CHARS]

    for encoding in ("utf-8", "utf-8-sig", "cp950", "big5"):
        try:
            text = data.decode(encoding)
            if truncated:
                text += "\n...[附件內容過長，已截斷]"
            return text.strip()
        except UnicodeDecodeError:
            continue

    return None


def _extract_display_payload(text: str) -> str:
    current = text.strip()
    for _ in range(3):
        if not current.startswith("{"):
            break
        try:
            payload = json.loads(current)
        except json.JSONDecodeError:
            break

        if not isinstance(payload, dict):
            break

        extracted = None
        for key in JSON_WRAPPER_KEYS:
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                extracted = value
                break

        if extracted is None:
            break
        current = extracted.strip()

    return current or text


def _decode_common_escapes(text: str) -> str:
    if "\\" not in text:
        return text

    text = text.replace("\\r\\n", "\n")
    text = text.replace("\\n", "\n")
    text = text.replace("\\r", "\n")
    text = text.replace("\\t", "\t")
    text = text.replace('\\"', '"')
    text = text.replace("\\'", "'")
    text = text.replace("\\\\", "\\")
    return text


def _normalize_latex_delimiters(text: str) -> str:
    text = text.replace("\\[", "$$")
    text = text.replace("\\]", "$$")
    text = text.replace("\\(", "$")
    text = text.replace("\\)", "$")
    return text


def _normalize_markdown_spacing(text: str) -> str:
    text = HEADING_RE.sub(r"\1 \2", text)
    text = LIST_FIX_RE.sub(r"\1 \2", text)

    lines = [line.rstrip() for line in text.splitlines()]
    normalized: list[str] = []

    def last_nonempty() -> str | None:
        for item in reversed(normalized):
            if item.strip():
                return item
        return None

    for idx, line in enumerate(lines):
        stripped = line.strip()
        is_heading = bool(re.match(r"^#{1,6}\s", stripped))
        is_list = bool(LIST_MARKER_RE.match(line))
        is_table = bool(TABLE_LINE_RE.match(stripped))
        prev_nonempty = last_nonempty()
        prev_is_table = bool(TABLE_LINE_RE.match(prev_nonempty.strip())) if prev_nonempty else False
        next_line = lines[idx + 1].strip() if idx + 1 < len(lines) else ""
        next_is_table = bool(TABLE_LINE_RE.match(next_line))

        if stripped and (
            is_heading
            or is_list
            or is_table
        ) and prev_nonempty and prev_nonempty.strip() and not (is_table and prev_is_table):
            if normalized and normalized[-1] != "":
                normalized.append("")

        normalized.append(line)

        if stripped and (
            is_heading
            or (is_table and not next_is_table)
        ):
            if idx + 1 < len(lines) and next_line and next_line != "":
                normalized.append("")

    text = "\n".join(normalized)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _normalize_text_for_display(text: str) -> str:
    text = _extract_display_payload(text)
    text = _decode_common_escapes(text)
    text = unicodedata.normalize("NFKC", text)
    text = CONTROL_CHAR_RE.sub("", text)
    text = _normalize_latex_delimiters(text)
    text = text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    text = text.replace("&nbsp;", " ")
    text = text.replace("&#39;", "'").replace("&quot;", '"')
    text = text.replace("\u200b", "").replace("\ufeff", "")
    text = _normalize_markdown_spacing(text)
    return text


def _normalize_stream_chunk(text: str) -> str:
    text = _decode_common_escapes(text)
    text = text.replace("&nbsp;", " ")
    text = text.replace("\u200b", "")
    return CONTROL_CHAR_RE.sub("", text)


def _truncate_for_ui(text: str, limit: int) -> tuple[str, bool]:
    if len(text) <= limit:
        return text, False

    truncated = text[:limit].rstrip()
    cut_at = max(truncated.rfind("\n\n"), truncated.rfind("\n"), truncated.rfind(" "))
    if cut_at >= int(limit * 0.6):
        truncated = truncated[:cut_at].rstrip()
    return truncated, True


def _build_final_message_payload(rendered_text: str) -> tuple[str, bool]:
    preview, was_truncated = _truncate_for_ui(rendered_text, MAX_UI_RENDER_CHARS)
    if not was_truncated:
        return preview, False

    preview += (
        "\n\n---\n"
        "訊息過長，為避免 UI 過載，這裡只顯示前半段預覽。"
        "完整內容請展開右側附加文字。"
    )
    return preview, True


def _format_math_segment(text: str) -> str:
    text = SUPERSCRIPT_PAREN_RE.sub(r"\1<sup>\2</sup>", text)
    text = SUPERSCRIPT_BRACE_RE.sub(r"\1<sup>\2</sup>", text)
    text = SUPERSCRIPT_SIMPLE_RE.sub(r"\1<sup>\2</sup>", text)
    text = SUBSCRIPT_PAREN_RE.sub(r"\1<sub>\2</sub>", text)
    text = SUBSCRIPT_BRACE_RE.sub(r"\1<sub>\2</sub>", text)
    text = SUBSCRIPT_SIMPLE_RE.sub(r"\1<sub>\2</sub>", text)
    text = FRACTION_RE.sub(r"<sup>\1</sup>&frasl;<sub>\2</sub>", text)
    return text


def _format_message_for_display(text: str) -> str:
    if not text:
        return text

    text = _normalize_text_for_display(text)
    parts = PROTECTED_BLOCK_RE.split(text)
    formatted: list[str] = []
    for part in parts:
        if not part:
            continue
        if PROTECTED_BLOCK_RE.fullmatch(part):
            formatted.append(part)
        else:
            formatted.append(_format_math_segment(part))

    rendered = "".join(formatted)
    rendered = re.sub(r"\n{3,}", "\n\n", rendered)
    return rendered.strip()


def _build_attachment_context(message: cl.Message) -> tuple[str, str | None]:
    base_text = (message.content or "").strip()
    elements = list(getattr(message, "elements", None) or [])
    if not elements:
        return base_text, None

    sections: list[str] = []
    image_path: str | None = None

    for index, element in enumerate(elements, start=1):
        name = str(_element_attr(element, "name", "") or f"attachment-{index}")
        raw_path = str(_element_attr(element, "path", "") or "")
        mime = str(_element_attr(element, "mime", "") or "")
        element_type = str(_element_attr(element, "type", "") or "file")

        if not raw_path:
            sections.append(
                f"[附件 {index}]\n檔名: {name}\n類型: {element_type}\n說明: 此附件沒有可讀取的本機路徑。"
            )
            continue

        path = Path(raw_path)
        display_path = _to_project_relative_path(raw_path) or raw_path

        if _is_image_element(element):
            if image_path is None:
                image_path = _to_project_relative_path(raw_path)
            sections.append(
                f"[圖片附件 {index}]\n檔名: {name}\nMIME: {mime or 'unknown'}\n路徑: {display_path}"
            )
            continue

        if _is_text_attachment(path, mime):
            text = _read_text_attachment(path)
            if text:
                sections.append(
                    f"[文字附件 {index}]\n檔名: {name}\nMIME: {mime or 'unknown'}\n內容:\n{text}"
                )
            else:
                sections.append(
                    f"[附件 {index}]\n檔名: {name}\nMIME: {mime or 'unknown'}\n路徑: {display_path}\n說明: 這個附件是文字型，但目前無法解碼內容。"
                )
            continue

        label = "音檔附件" if _is_audio_element(element) else "附件"
        sections.append(
            f"[{label} {index}]\n檔名: {name}\nMIME: {mime or 'unknown'}\n路徑: {display_path}"
        )

    merged_text = base_text
    if sections:
        attachment_block = "\n\n".join(sections)
        merged_text = f"{base_text}\n\n{attachment_block}" if base_text else attachment_block

    return merged_text, image_path


async def _stream_agent_reply(
    agent: Agent, user_text: str, *, image_path: str | None = None
) -> str:
    _sanitize_agent_history(agent)

    msg = cl.Message(content="")
    await msg.send()

    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[str | None] = asyncio.Queue()

    def on_token(token: str) -> None:
        loop.call_soon_threadsafe(queue.put_nowait, token)

    async def consume_tokens() -> None:
        buffer = ""
        streamed_chars = 0
        sent_overflow_notice = False
        while True:
            token = await queue.get()
            if token is None:
                break
            buffer += token
            if len(buffer) < STREAM_BATCH_MIN_CHARS and not STREAM_FLUSH_RE.search(buffer):
                continue

            chunk = _normalize_stream_chunk(buffer)
            remaining = MAX_UI_STREAM_CHARS - streamed_chars
            if remaining > 0:
                safe_chunk = chunk[:remaining]
                if safe_chunk:
                    await msg.stream_token(safe_chunk)
                    streamed_chars += len(safe_chunk)
            elif not sent_overflow_notice:
                await msg.stream_token(
                    "\n\n[回覆過長，後續內容已停止即時串流，稍後會整理成較穩定的最終顯示。]"
                )
                sent_overflow_notice = True
            buffer = ""

        if buffer:
            chunk = _normalize_stream_chunk(buffer)
            remaining = MAX_UI_STREAM_CHARS - streamed_chars
            if remaining > 0:
                safe_chunk = chunk[:remaining]
                if safe_chunk:
                    await msg.stream_token(safe_chunk)
                    streamed_chars += len(safe_chunk)
            elif not sent_overflow_notice:
                await msg.stream_token(
                    "\n\n[回覆過長，後續內容已停止即時串流，稍後會整理成較穩定的最終顯示。]"
                )

    consumer = asyncio.create_task(consume_tokens())

    try:
        try:
            final_text = await asyncio.to_thread(
                agent.chat,
                user_text,
                image_path=image_path,
                on_token=on_token,
            )
        except Exception as e:
            if not _is_empty_assistant_error(e) or not _sanitize_agent_history(agent):
                raise
            final_text = await asyncio.to_thread(
                agent.chat,
                user_text,
                image_path=image_path,
                on_token=on_token,
            )
    finally:
        loop.call_soon_threadsafe(queue.put_nowait, None)
        await consumer

    if not final_text.strip():
        _sanitize_agent_history(agent)
        final_text = "這次沒有產生可顯示的回覆，已自動清理空白 assistant 訊息。請再試一次。"

    rendered_text = _format_message_for_display(final_text)
    msg.content, was_truncated = _build_final_message_payload(rendered_text)
    if was_truncated:
        msg.elements = [
            cl.Text(
                name="完整回覆",
                content=rendered_text,
                display="side",
                language="markdown",
            )
        ]
    else:
        msg.elements = []
    await msg.update()
    return final_text


@cl.on_chat_start
async def start() -> None:
    try:
        agent = Agent.from_env()
    except RuntimeError as e:
        await cl.Message(content=str(e)).send()
        return

    cl.user_session.set(SESSION_AGENT_KEY, agent)
    await cl.Message(
        content=(
            "聊天 UI 已準備完成，輸入訊息與 Agent 對話。"
        )
    ).send()


@cl.on_message
async def handle_message(message: cl.Message) -> None:
    user_text, image_path = _build_attachment_context(message)
    if not user_text.strip():
        await cl.Message(content="請先輸入一段訊息，或上傳至少一個附件。").send()
        return

    agent = cl.user_session.get(SESSION_AGENT_KEY)
    if agent is None:
        try:
            agent = Agent.from_env()
        except RuntimeError as e:
            await cl.Message(content=str(e)).send()
            return
        cl.user_session.set(SESSION_AGENT_KEY, agent)

    try:
        await _stream_agent_reply(agent, user_text, image_path=image_path)
    except Exception as e:
        await cl.Message(content=f"處理訊息時發生錯誤：{e}").send()
