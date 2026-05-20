import base64
import copy
import json
import mimetypes
import os
import platform
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool, tool
from langchain_openai import ChatOpenAI

load_dotenv()

WORKSPACE_ROOT = Path(__file__).resolve().parent
MEMORY_DIR = WORKSPACE_ROOT / "memory"
MEMORY_FILE = MEMORY_DIR / "MEMORY.md"
MEMORY_HISTORY_FILE = MEMORY_DIR / "HISTORY.md"
BUILTIN_SKILLS_DIR = WORKSPACE_ROOT / "builtin_skills"
TOKEN_BUDGET = int(os.getenv("TOKEN_BUDGET", "12000"))
MEMORY_MAX_CHARS = int(os.getenv("MEMORY_MAX_CHARS", "6000"))
MAX_TOOL_OUTPUT_CHARS = int(os.getenv("MAX_TOOL_OUTPUT_CHARS", "2000"))
KEEP_RECENT_TOOL_MESSAGES = int(os.getenv("KEEP_RECENT_TOOL_MESSAGES", "4"))
CONSOLIDATION_MAX_RETRIES = int(os.getenv("CONSOLIDATION_MAX_RETRIES", "3"))


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def append_history_line(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    line = f"[{stamp}] {text.strip()}\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line)


def get_identity() -> str:
    system_name = platform.system() or "Unknown"
    shell_hint = (
        "目前環境偏向 Windows / PowerShell，exec 請使用單行 PowerShell 相容指令，勿使用 Bash heredoc、`<<`、`&&` 串多段腳本。"
        if os.name == "nt"
        else "目前環境偏向 Unix shell，exec 仍只允許單行指令，避免假設額外 shell 功能。"
    )
    return (
        "你是課堂中的 Agent 助手，必須使用繁體中文回覆，內容要具體、誠實、可執行。\n"
        "【本場次顯示名稱】法鬥超人\n"
        "【工具規則】遇到計算、讀檔、列目錄、改檔、執行命令等需求時，應優先使用工具，不可假裝已經查過或執行過。\n"
        f"【執行環境】platform.system()={system_name}，os.name={os.name}。{shell_hint}\n"
        "【exec 注意】請依執行環境選擇 shell 寫法，勿假設 Linux Bash。執行 Python 時請先 write_file，再 exec `uv run python 相對路徑`。"
    )


def safe_resolve(path_str: str) -> Path:
    raw = Path(path_str)
    full = (WORKSPACE_ROOT / raw).resolve() if not raw.is_absolute() else raw.resolve()
    if full != WORKSPACE_ROOT and WORKSPACE_ROOT not in full.parents:
        raise ValueError("path escapes workspace")
    return full


def to_workspace_relative(path: Path) -> str:
    return path.resolve().relative_to(WORKSPACE_ROOT).as_posix()


@tool("read_file")
def read_file(path: str) -> str:
    """讀取 workspace 內 UTF-8 文字檔內容。需要檢查檔案內容時必須使用此工具。"""
    target = safe_resolve(path)
    return target.read_text(encoding="utf-8")


@tool("write_file")
def write_file(path: str, content: str) -> str:
    """覆寫 workspace 內文字檔。建立或更新程式碼、設定檔時使用。"""
    target = safe_resolve(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"wrote {to_workspace_relative(target)} ({len(content)} chars)"


@tool("edit_file")
def edit_file(path: str, old_text: str, new_text: str) -> str:
    """將檔案中的第一個 old_text 替換成 new_text。局部修改既有檔案時使用。"""
    target = safe_resolve(path)
    content = target.read_text(encoding="utf-8")
    if old_text not in content:
        raise ValueError("old_text not found")
    updated = content.replace(old_text, new_text, 1)
    target.write_text(updated, encoding="utf-8")
    return f"edited {to_workspace_relative(target)}"


@tool("list_dir")
def list_dir(path: str = ".") -> str:
    """列出 workspace 內指定資料夾的第一層項目。需要探索目錄結構時使用。"""
    target = safe_resolve(path)
    if not target.exists():
        raise ValueError("path does not exist")
    if not target.is_dir():
        raise ValueError("path is not a directory")
    lines = []
    for item in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        kind = "dir" if item.is_dir() else "file"
        lines.append(f"{kind}\t{to_workspace_relative(item)}")
    return "\n".join(lines) or "(empty)"


def run_exec(command: str) -> str:
    if "\n" in command or "\r" in command:
        raise ValueError("exec only accepts a single-line command")
    if os.name == "nt":
        proc = subprocess.run(
            ["powershell", "-NoLogo", "-Command", command],
            cwd=WORKSPACE_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    else:
        proc = subprocess.run(
            ["/bin/sh", "-lc", command],
            cwd=WORKSPACE_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    output = (proc.stdout or "") + (proc.stderr or "")
    if len(output) > MAX_TOOL_OUTPUT_CHARS:
        output = output[:MAX_TOOL_OUTPUT_CHARS] + "\n...[truncated]"
    return f"exit_code={proc.returncode}\n{output}".strip()


@tool("exec")
def exec_tool(command: str) -> str:
    """在 workspace 內執行單行 shell 命令，回傳 exit code 與輸出。"""
    return run_exec(command)


TOOLS = [read_file, write_file, edit_file, list_dir, exec_tool]
TOOL_BY_NAME = {tool_.name: tool_ for tool_ in TOOLS}


def tool_parameters(tool_: BaseTool) -> dict[str, Any]:
    schema = tool_.args_schema.model_json_schema() if tool_.args_schema else {"type": "object", "properties": {}}
    return {
        "type": "object",
        "properties": schema.get("properties", {}),
        "required": schema.get("required", []),
    }


def cast_scalar(value: Any, schema: dict[str, Any]) -> Any:
    expected = schema.get("type")
    if expected == "integer" and isinstance(value, str) and value.strip().lstrip("-").isdigit():
        return int(value)
    if expected == "number" and isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return value
    if expected == "boolean" and isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "false"}:
            return lowered == "true"
    return value


def cast_params(raw: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    props = schema.get("properties", {})
    casted: dict[str, Any] = {}
    for key, value in raw.items():
        if key in props:
            casted[key] = cast_scalar(value, props[key])
        else:
            casted[key] = value
    return casted


def validate_params(params: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    props = schema.get("properties", {})
    required = schema.get("required", [])
    for key in required:
        if key not in params:
            errors.append(f"missing required field: {key}")
    for key, value in params.items():
        if key not in props:
            continue
        expected = props[key].get("type")
        if expected == "string" and not isinstance(value, str):
            errors.append(f"{key} must be string")
        elif expected == "integer" and not isinstance(value, int):
            errors.append(f"{key} must be integer")
        elif expected == "number" and not isinstance(value, (int, float)):
            errors.append(f"{key} must be number")
        elif expected == "boolean" and not isinstance(value, bool):
            errors.append(f"{key} must be boolean")
    return errors


def normalize_tool_args(raw: Any) -> dict[str, Any] | None:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return None
        return parsed if isinstance(parsed, dict) else None
    return None


def prepare_tool_call(name: str, raw: Any) -> tuple[BaseTool | None, dict[str, Any], str | None]:
    tool_ = TOOL_BY_NAME.get(name)
    if tool_ is None:
        return None, {}, f"unknown tool: {name}"
    params = normalize_tool_args(raw)
    if params is None:
        return None, {}, f"tool args for {name} must be a JSON object"
    schema = tool_parameters(tool_)
    params = cast_params(params, schema)
    errors = validate_params(params, schema)
    if errors:
        return None, {}, "; ".join(errors)
    return tool_, params, None


def stream_to_ai_message(llm: Any, messages: list[BaseMessage], echo: bool) -> AIMessage:
    collected_content: str | list[Any] = ""
    tool_calls: list[dict[str, Any]] = []
    seen_tool_ids: set[str] = set()
    additional_kwargs: dict[str, Any] = {}

    for chunk in llm.stream(messages):
        piece = chunk.content
        if echo and isinstance(piece, str) and piece:
            print(piece, end="", flush=True)
        if isinstance(piece, str):
            collected_content += piece
        elif isinstance(piece, list):
            if not isinstance(collected_content, list):
                collected_content = []
            collected_content.extend(piece)
        chunk_calls = getattr(chunk, "tool_calls", None) or []
        for call in chunk_calls:
            call_id = call.get("id", "")
            if call_id and call_id in seen_tool_ids:
                continue
            if call_id:
                seen_tool_ids.add(call_id)
            tool_calls.append(call)
        if getattr(chunk, "additional_kwargs", None):
            additional_kwargs.update(chunk.additional_kwargs)

    return AIMessage(content=collected_content, tool_calls=tool_calls, additional_kwargs=additional_kwargs)


def serialize_tool_calls(tool_calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return json.loads(json.dumps(tool_calls, ensure_ascii=False))


def user_row_dict(text: str, image_rel: str | None, media_type: str | None) -> dict[str, Any]:
    row: dict[str, Any] = {
        "role": "user",
        "content": text,
        "timestamp": now_text(),
    }
    if image_rel:
        row["image_path"] = image_rel
    if media_type:
        row["media_type"] = media_type
    return row


def assistant_row_dict(message: AIMessage) -> dict[str, Any]:
    row: dict[str, Any] = {
        "role": "assistant",
        "content": message.content if isinstance(message.content, str) else json.dumps(message.content, ensure_ascii=False),
        "timestamp": now_text(),
    }
    if message.tool_calls:
        row["tool_calls"] = serialize_tool_calls(message.tool_calls)
    return row


def tool_row_dict(message: ToolMessage) -> dict[str, Any]:
    return {
        "role": "tool",
        "content": str(message.content),
        "timestamp": now_text(),
        "tool_call_id": message.tool_call_id,
        "name": message.name or "",
    }


def history_to_rows(history: list[BaseMessage]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for message in history:
        if isinstance(message, HumanMessage):
            rows.append(user_row_dict(str(message.content), None, None))
        elif isinstance(message, ToolMessage):
            rows.append(tool_row_dict(message))
        elif isinstance(message, AIMessage):
            rows.append(assistant_row_dict(message))
    return rows


def load_user_row_to_history_human(row: dict[str, Any]) -> HumanMessage:
    text = str(row.get("content", ""))
    image_path = row.get("image_path")
    media_type = row.get("media_type")
    if image_path:
        placeholder = f"[此回合曾附圖，路徑：{image_path}]"
        if media_type:
            placeholder += f" (media_type={media_type})"
        text = f"{text}\n\n{placeholder}" if text else placeholder
    return HumanMessage(content=text)


def row_to_message(row: dict[str, Any]) -> BaseMessage | None:
    role = row.get("role")
    if role == "user":
        return load_user_row_to_history_human(row)
    if role == "assistant":
        tool_calls = row.get("tool_calls") or []
        content = row.get("content", "")
        return AIMessage(content=content, tool_calls=tool_calls)
    if role == "tool":
        return ToolMessage(
            content=str(row.get("content", "")),
            tool_call_id=str(row.get("tool_call_id", "")),
            name=str(row.get("name", "")) or None,
        )
    return None


def default_session_meta() -> dict[str, Any]:
    stamp = now_text()
    return {
        "_type": "metadata",
        "key": "default-session",
        "created_at": stamp,
        "updated_at": stamp,
        "metadata": {},
        "last_consolidated": 0,
    }


def load_session_jsonl(path: Path) -> tuple[dict[str, Any], list[BaseMessage]]:
    if not path.exists():
        return default_session_meta(), []

    meta = default_session_meta()
    history: list[BaseMessage] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("_type") == "metadata":
                meta.update(row)
                continue
            message = row_to_message(row)
            if message is not None:
                history.append(message)
    return meta, history


def save_session_jsonl(path: Path, meta: dict[str, Any], history: list[BaseMessage]) -> None:
    meta = dict(meta)
    if not meta.get("created_at"):
        meta["created_at"] = now_text()
    meta["updated_at"] = now_text()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        fh.write(json.dumps(meta, ensure_ascii=False) + "\n")
        for row in history_to_rows(history):
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def message_to_text(message: BaseMessage) -> str:
    role = "message"
    if isinstance(message, HumanMessage):
        role = "user"
    elif isinstance(message, ToolMessage):
        role = "tool"
    elif isinstance(message, AIMessage):
        role = "assistant"

    content = message.content
    if isinstance(content, str):
        body = content
    else:
        body = json.dumps(content, ensure_ascii=False)
    if isinstance(message, AIMessage) and message.tool_calls:
        body += "\nTOOL_CALLS=" + json.dumps(message.tool_calls, ensure_ascii=False)
    if isinstance(message, ToolMessage):
        body += f"\nTOOL_CALL_ID={message.tool_call_id}"
    return f"{role}: {body}"


def estimate_message_tokens(message: BaseMessage) -> int:
    return len(message_to_text(message))


def request_cost_chars(messages: list[BaseMessage]) -> int:
    return sum(estimate_message_tokens(message) for message in messages)


def user_turn_starts(history: list[BaseMessage]) -> list[int]:
    return [index for index, message in enumerate(history) if isinstance(message, HumanMessage)]


def pick_consolidation_boundary(history: list[BaseMessage], start_index: int, max_chars: int) -> int:
    starts = [index for index in user_turn_starts(history) if index >= start_index]
    if not starts:
        return start_index

    boundary = starts[0]
    for index in reversed(starts):
        if request_cost_chars(history[index:]) <= max_chars:
            boundary = index
        else:
            break
    return boundary


def trim_history_to_budget(history: list[BaseMessage], max_chars: int) -> list[BaseMessage]:
    if request_cost_chars(history) <= max_chars:
        return history
    boundary = pick_consolidation_boundary(history, 0, max_chars)
    return history[boundary:]


def tool_call_ids(message: AIMessage) -> list[str]:
    ids: list[str] = []
    for call in message.tool_calls:
        call_id = call.get("id")
        if isinstance(call_id, str) and call_id:
            ids.append(call_id)
    return ids


def drop_orphan_tool_messages(history: list[BaseMessage]) -> list[BaseMessage]:
    cleaned: list[BaseMessage] = []
    open_calls: set[str] = set()
    for message in history:
        if isinstance(message, AIMessage):
            open_calls.update(tool_call_ids(message))
            cleaned.append(message)
        elif isinstance(message, ToolMessage):
            if message.tool_call_id in open_calls:
                cleaned.append(message)
        else:
            cleaned.append(message)
    return cleaned


def backfill_missing_tool_messages(history: list[BaseMessage]) -> list[BaseMessage]:
    rebuilt: list[BaseMessage] = []
    index = 0
    while index < len(history):
        message = history[index]
        rebuilt.append(message)
        if isinstance(message, AIMessage) and message.tool_calls:
            expected = tool_call_ids(message)
            seen: set[str] = set()
            probe = index + 1
            while probe < len(history) and isinstance(history[probe], ToolMessage):
                seen.add(history[probe].tool_call_id)
                rebuilt.append(history[probe])
                probe += 1
            for missing in expected:
                if missing not in seen:
                    rebuilt.append(
                        ToolMessage(
                            content="[tool result unavailable]",
                            tool_call_id=missing,
                            name="missing_tool_result",
                        )
                    )
            index = probe
            continue
        index += 1
    return rebuilt


def compact_tool_message(message: ToolMessage, is_recent: bool) -> ToolMessage:
    content = str(message.content)
    if len(content) > MAX_TOOL_OUTPUT_CHARS:
        content = content[:MAX_TOOL_OUTPUT_CHARS] + "\n...[truncated]"
    if not is_recent and len(content) > 400:
        content = content[:400] + "\n...[older tool output compacted]"
    return ToolMessage(content=content, tool_call_id=message.tool_call_id, name=message.name)


def compact_tool_outputs(history: list[BaseMessage]) -> list[BaseMessage]:
    tool_indexes = [index for index, message in enumerate(history) if isinstance(message, ToolMessage)]
    recent_indexes = set(tool_indexes[-KEEP_RECENT_TOOL_MESSAGES:])
    compacted: list[BaseMessage] = []
    for index, message in enumerate(history):
        if isinstance(message, ToolMessage):
            compacted.append(compact_tool_message(message, index in recent_indexes))
        else:
            compacted.append(message)
    return compacted


def messages_for_model(
    system_message: BaseMessage,
    history: list[BaseMessage],
    human_message: HumanMessage,
    max_chars: int,
) -> list[BaseMessage]:
    cleaned_history = drop_orphan_tool_messages(copy.deepcopy(history))
    cleaned_history = backfill_missing_tool_messages(cleaned_history)
    cleaned_history = compact_tool_outputs(cleaned_history)
    if request_cost_chars(cleaned_history) > max_chars:
        cleaned_history = trim_history_to_budget(cleaned_history, max_chars)
    return [copy.deepcopy(system_message), *cleaned_history, copy.deepcopy(human_message)]


def memory_block_for_system() -> str:
    if not MEMORY_FILE.exists():
        return ""
    text = MEMORY_FILE.read_text(encoding="utf-8").strip()
    if not text:
        return ""
    if len(text) > MEMORY_MAX_CHARS:
        text = text[-MEMORY_MAX_CHARS:]
    return f"## Long-term Memory\n\n{text}"


@dataclass
class SkillEntry:
    name: str
    path: Path
    source: str
    description: str
    always: bool
    body: str


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text.strip()
    lines = text.splitlines()
    end_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end_index = index
            break
    if end_index is None:
        return {}, text.strip()

    meta: dict[str, str] = {}
    for raw in lines[1:end_index]:
        if ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        meta[key.strip()] = value.strip()
    body = "\n".join(lines[end_index + 1 :]).strip()
    return meta, body


class SkillsLoader:
    def __init__(self, workspace: Path, builtin_skills_dir: Path) -> None:
        self.workspace_skills = workspace / "skills"
        self.builtin_skills = builtin_skills_dir

    def _entries_from_dir(self, root: Path, source: str, skip: set[str]) -> list[SkillEntry]:
        if not root.exists():
            return []
        entries: list[SkillEntry] = []
        for skill_dir in sorted(root.iterdir()):
            skill_file = skill_dir / "SKILL.md"
            if not skill_dir.is_dir() or not skill_file.exists() or skill_dir.name in skip:
                continue
            text = skill_file.read_text(encoding="utf-8")
            meta, body = split_frontmatter(text)
            name = skill_dir.name
            description = meta.get("description", name)
            always = meta.get("always", "false").lower() == "true"
            entries.append(
                SkillEntry(
                    name=name,
                    path=skill_file,
                    source=source,
                    description=description,
                    always=always,
                    body=body,
                )
            )
        return entries

    def list_skills(self) -> list[SkillEntry]:
        workspace_entries = self._entries_from_dir(self.workspace_skills, "workspace", set())
        workspace_names = {entry.name for entry in workspace_entries}
        builtin_entries = self._entries_from_dir(self.builtin_skills, "builtin", workspace_names)
        return workspace_entries + builtin_entries

    def load_skill(self, name: str) -> str | None:
        for root in (self.workspace_skills, self.builtin_skills):
            candidate = root / name / "SKILL.md"
            if candidate.exists():
                return candidate.read_text(encoding="utf-8")
        return None


def build_skills_summary(entries: list[SkillEntry]) -> str:
    items = [entry for entry in entries if not entry.always]
    if not items:
        return ""
    lines = [f"- **{entry.name}**：{entry.description} `{entry.path.relative_to(WORKSPACE_ROOT).as_posix()}`" for entry in items]
    return "\n".join(lines)


def build_system_prompt(loader: SkillsLoader) -> str:
    parts = [get_identity()]
    memory_block = memory_block_for_system()
    if memory_block:
        parts.append(memory_block)

    entries = loader.list_skills()
    active = [entry for entry in entries if entry.always]
    if active:
        active_body = "\n\n---\n\n".join(f"### Skill: {entry.name}\n\n{entry.body}" for entry in active)
        parts.append(f"# Active Skills\n\n{active_body}")

    summary = build_skills_summary(entries)
    if summary:
        intro = (
            "以下是可用技能摘要。若任務需要，請先用 `read_file` 讀取對應路徑的 `SKILL.md` 再依流程執行；"
            "若需要額外套件或環境，請先依該 skill 或專案說明處理。"
        )
        parts.append(f"# Skills\n\n{intro}\n\n{summary}")
    return "\n\n---\n\n".join(parts)


def history_slice_for_consolidation(history: list[BaseMessage], last_consolidated: int) -> tuple[int, list[BaseMessage]]:
    starts = [index for index in user_turn_starts(history) if index >= last_consolidated]
    if len(starts) < 2:
        return last_consolidated, []

    chunk_end = starts[1]
    while chunk_end < len(history):
        remaining = history[chunk_end:]
        if request_cost_chars(remaining) <= TOKEN_BUDGET // 2:
            break
        later_starts = [index for index in starts if index > chunk_end]
        if not later_starts:
            break
        chunk_end = later_starts[0]
    if chunk_end <= last_consolidated:
        return last_consolidated, []
    return chunk_end, history[last_consolidated:chunk_end]


def build_consolidation_prompt(memory_text: str, chunk: list[BaseMessage]) -> list[BaseMessage]:
    transcript = "\n\n".join(message_to_text(message) for message in chunk)
    instruction = (
        "你要把舊對話濃縮成長期記憶。請只回傳 JSON 物件，且只能有兩個鍵："
        '`history_entry"` 與 `"memory_update"`。'
        "history_entry 必須是一行摘要；memory_update 必須是完整 markdown，內容只保留未來仍有用的狀態、偏好、決策與下一步。"
        "不要逐字抄寫對話，不要保留冗長工具輸出。"
    )
    user_text = f"【現有 MEMORY】\n{memory_text or '(empty)'}\n\n【待整併 transcript】\n{transcript}"
    return [SystemMessage(content=instruction), HumanMessage(content=user_text)]


def parse_consolidation_result(text: str) -> tuple[str, str] | None:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    history_entry = data.get("history_entry")
    memory_update = data.get("memory_update")
    if isinstance(history_entry, str) and isinstance(memory_update, str):
        return history_entry.strip().replace("\n", " "), memory_update.strip()
    return None


def run_consolidation_if_needed(llm: ChatOpenAI, meta: dict[str, Any], history: list[BaseMessage], loader: SkillsLoader) -> None:
    while True:
        system_text = build_system_prompt(loader)
        last_consolidated = int(meta.get("last_consolidated", 0))
        pending = history[last_consolidated:]
        projected = request_cost_chars([SystemMessage(content=system_text), *pending])
        if projected <= TOKEN_BUDGET:
            return

        chunk_end, chunk = history_slice_for_consolidation(history, last_consolidated)
        if not chunk:
            return

        current_memory = MEMORY_FILE.read_text(encoding="utf-8") if MEMORY_FILE.exists() else ""
        prompt = build_consolidation_prompt(current_memory, chunk)
        parsed: tuple[str, str] | None = None
        for _ in range(CONSOLIDATION_MAX_RETRIES):
            response = llm.invoke(prompt)
            if isinstance(response.content, str):
                parsed = parse_consolidation_result(response.content)
                if parsed:
                    break

        if parsed is None:
            append_history_line(MEMORY_HISTORY_FILE, "[CONSOLIDATION-FAILED] unable to parse consolidation result")
            return

        history_entry, memory_update = parsed
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        MEMORY_FILE.write_text(memory_update, encoding="utf-8")
        append_history_line(MEMORY_HISTORY_FILE, history_entry)
        meta["last_consolidated"] = chunk_end
        session_path = Path(os.getenv("SESSION_JSONL_PATH", "session.jsonl"))
        save_session_jsonl(session_path, meta, history)


def guess_media_type(path: Path) -> str:
    guessed, _ = mimetypes.guess_type(path.name)
    return guessed or "image/png"


def image_bytes_to_data_url(data: bytes, media_type: str) -> str:
    encoded = base64.b64encode(data).decode("ascii")
    return f"data:{media_type};base64,{encoded}"


def build_human_message_for_current_turn(text: str, image_rel: str | None) -> HumanMessage:
    if not image_rel:
        return HumanMessage(content=text)

    full_path = safe_resolve(image_rel)
    if not full_path.is_file():
        print(f"[warn] 找不到圖片，將改用純文字送模：{image_rel}")
        return HumanMessage(content=text)

    media_type = guess_media_type(full_path)
    data_url = image_bytes_to_data_url(full_path.read_bytes(), media_type)
    return HumanMessage(
        content=[
            {"type": "text", "text": text},
            {"type": "image_url", "image_url": {"url": data_url}},
        ]
    )


def parse_user_input(raw: str) -> tuple[str, str | None]:
    text = raw.strip()
    if not text.startswith("/image "):
        return text, None

    remainder = text[len("/image ") :].strip()
    if not remainder:
        return "請描述這張圖片。", None

    parts = remainder.split(maxsplit=1)
    image_path = parts[0]
    prompt = parts[1].strip() if len(parts) > 1 else "請描述這張圖片。"
    return prompt, image_path


def placeholder_human_for_history(text: str, image_rel: str | None, media_type: str | None) -> HumanMessage:
    if not image_rel:
        return HumanMessage(content=text)
    placeholder = f"[此回合曾附圖，路徑：{image_rel}]"
    if media_type:
        placeholder += f" (media_type={media_type})"
    content = f"{text}\n\n{placeholder}" if text else placeholder
    return HumanMessage(content=content)


def invoke_tool_call(tool_call: dict[str, Any]) -> ToolMessage:
    name = tool_call.get("name", "")
    tool_call_id = tool_call.get("id", "")
    tool_, params, error = prepare_tool_call(name, tool_call.get("args", {}))
    if error:
        return ToolMessage(content=f"[tool error] {error}", tool_call_id=tool_call_id, name=name or "tool")
    try:
        result = tool_.invoke(params)
        return ToolMessage(content=str(result), tool_call_id=tool_call_id, name=name)
    except Exception as exc:
        return ToolMessage(content=f"[tool error] {exc}", tool_call_id=tool_call_id, name=name)


def run_react_turn(
    llm_with_tools: Any,
    system_message: SystemMessage,
    history: list[BaseMessage],
    human_message: HumanMessage,
) -> list[BaseMessage]:
    turn_messages: list[BaseMessage] = []
    pending_messages = [system_message, *history, human_message]

    while True:
        response = stream_to_ai_message(llm_with_tools, pending_messages, echo=True)
        turn_messages.append(response)
        if not response.tool_calls:
            break
        for tool_call in response.tool_calls:
            tool_message = invoke_tool_call(tool_call)
            turn_messages.append(tool_message)
        pending_messages = [system_message, *history, human_message, *turn_messages]
    return turn_messages


def main() -> None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[ERROR] 找不到 OPENAI_API_KEY，請先在 .env 設定。")
        return

    model = os.getenv("MODEL", "gpt-4o")
    base_url = os.getenv("BASE_URL") or None
    session_path = Path(os.getenv("SESSION_JSONL_PATH", "session.jsonl"))

    llm = ChatOpenAI(
        model=model,
        temperature=0.3,
        api_key=api_key,
        base_url=base_url,
    )
    llm_with_tools = llm.bind_tools(TOOLS)

    meta, history = load_session_jsonl(session_path)
    loader = SkillsLoader(WORKSPACE_ROOT, BUILTIN_SKILLS_DIR)

    print("================= Agent Ready =================")
    print(f"MODEL: {model}")
    print("輸入 `exit` / `quit` / `bye` 可離開。")
    print("若要附圖，請輸入：/image 相對路徑 你的問題")

    while True:
        try:
            raw = input("\n[USER]: ").strip()
        except EOFError:
            print("\n[AI]: 偵測到輸入結束，程式已安全退出。")
            break
        except KeyboardInterrupt:
            print("\n[AI]: 已收到中斷指令，程式已安全退出。")
            break
        if raw.lower() in {"exit", "quit", "bye", "離開"}:
            print("\n[AI]: 下次見。")
            break
        if not raw:
            continue

        user_text, image_rel = parse_user_input(raw)
        media_type = None
        if image_rel:
            try:
                media_type = guess_media_type(safe_resolve(image_rel))
            except Exception:
                media_type = None

        history_human = placeholder_human_for_history(user_text, image_rel, media_type)
        current_human = build_human_message_for_current_turn(user_text, image_rel)

        system_prompt = build_system_prompt(loader)
        system_message = SystemMessage(content=system_prompt)

        run_consolidation_if_needed(llm, meta, history, loader)
        system_prompt = build_system_prompt(loader)
        system_message = SystemMessage(content=system_prompt)

        model_messages = messages_for_model(
            system_message=system_message,
            history=history,
            human_message=current_human,
            max_chars=TOKEN_BUDGET // 2,
        )

        print("\n[AI]: ", end="", flush=True)
        turn_history = run_react_turn(
            llm_with_tools=llm_with_tools,
            system_message=model_messages[0],
            history=model_messages[1:-1],
            human_message=model_messages[-1],
        )
        print()

        history.append(history_human)
        history.extend(turn_history)
        save_session_jsonl(session_path, meta, history)


if __name__ == "__main__":
    main()
