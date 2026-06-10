from __future__ import annotations

import re
import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SHELL_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from studio_shell.page_shell import page_shell
from studio_shell.shell_ui import (
    format_extra_context,
    inject_style,
    load_page_data,
    save_page_data,
    shared_data_path,
)

PAGE_NAME = "學習歷程製作"
BUTTON_STATE_KEY = "learning_portfolio_active_skill"

st.set_page_config(page_title="學習歷程製作", page_icon="📘", layout="wide")
inject_style()

SKILL_BUTTONS = [
    (
        "生成簡報",
        "根據左欄的主題、目標校系、相關經歷與反思心得，產出一份學習歷程簡報大綱，包含封面、動機、經歷、反思與結尾。",
    ),
    (
        "建立簡報主題",
        "根據左欄內容，設計一個適合學習歷程簡報的視覺主題，包含色彩、字體、版面與風格建議。",
    ),
    (
        "分析目前投影片",
        "請根據目前輸入內容，推測這份學習歷程簡報目前最適合的頁面結構，並指出每一頁應放什麼重點。",
    ),
    (
        "規劃投影片內容",
        "請用投影片編排的方式，將左欄內容拆成逐頁大綱，並說明每頁標題與重點。",
    ),
    (
        "套用修改建議",
        "請根據左欄內容，提出可直接套用到學習歷程簡報的修改建議，包含文字精簡、結構調整與表達優化。",
    ),
]

SKILL_MAP = {
    "生成簡報": "create-slide",
    "建立簡報主題": "create-theme",
    "分析目前投影片": "current-slide",
    "規劃投影片內容": "slide-authoring",
    "套用修改建議": "apply-comments",
}


def parse_skill_result_to_slides(skill_result: str) -> list[dict]:
    if not skill_result.strip():
        return []

    slides: list[dict] = []
    sections = re.split(r"\n(?=## )", skill_result.strip())
    for section in sections:
        section = section.strip()
        if not section.startswith("## "):
            continue

        lines = [line.rstrip() for line in section.splitlines() if line.strip()]
        if not lines:
            continue

        title = re.sub(r"^##\s*", "", lines[0]).strip()
        body_lines: list[str] = []
        bullets: list[str] = []

        for line in lines[1:]:
            cleaned = line.strip()
            if cleaned.startswith("- "):
                bullets.append(cleaned[2:].strip())
            else:
                body_lines.append(cleaned)

        slides.append(
            {
                "title": title,
                "body": "\n".join(body_lines).strip(),
                "bullets": bullets,
            }
        )

    return slides


def build_skill_request(
    skill_label: str,
    nickname: str,
    theme: str,
    target_school: str,
    experience: str,
    reflection: str,
) -> dict:
    return {
        "requested": True,
        "skill_name": SKILL_MAP.get(skill_label, ""),
        "button_label": skill_label,
        "page": PAGE_NAME,
        "inputs": {
            "nickname": nickname,
            "theme": theme,
            "target_school": target_school,
            "experience": experience,
            "reflection": reflection,
        },
    }


def build_agent_prompt(skill_label: str, skill_description: str, skill_request: dict) -> str:
    inputs = skill_request.get("inputs", {})
    return (
        f"請使用 {skill_request.get('skill_name', '對應 skill')} skill 處理「{skill_label}」需求。\n\n"
        f"頁面：{PAGE_NAME}\n"
        f"來源：studio page button\n"
        f"按鈕：{skill_label}\n"
        f"需求說明：{skill_description}\n\n"
        "使用者輸入：\n"
        f"- 暱稱：{inputs.get('nickname') or '（未填）'}\n"
        f"- 主題：{inputs.get('theme') or '（未填）'}\n"
        f"- 目標校系：{inputs.get('target_school') or '（未填）'}\n"
        f"- 相關經歷：{inputs.get('experience') or '（未填）'}\n"
        f"- 反思心得：{inputs.get('reflection') or '（未填）'}\n\n"
        "請根據以上內容輸出適合學習歷程製作情境的結果。"
    )


def inject_skill_button_style(active_index: int | None) -> None:
    base_css = """
    <style>
    div[data-testid="stHorizontalBlock"] div[data-testid="column"] button {
        background-color: white;
        color: #1f2937;
        border: 1px solid #d1d5db;
    }
    div[data-testid="stHorizontalBlock"] div[data-testid="column"] button:hover {
        border: 1px solid #93c5fd;
        color: #1d4ed8;
    }
    </style>
    """
    st.markdown(base_css, unsafe_allow_html=True)

    if active_index is None:
        return

    active_css = f"""
    <style>
    div[data-testid="stHorizontalBlock"] div[data-testid="column"]:nth-child({active_index + 1}) button {{
        background-color: #dbeafe;
        color: #1d4ed8;
        border: 1px solid #93c5fd;
    }}
    </style>
    """
    st.markdown(active_css, unsafe_allow_html=True)


def render_main() -> str:
    state = load_page_data(PAGE_NAME, shell_root=SHELL_ROOT)

    st.markdown("#### 學習歷程製作")

    nickname = st.text_input(
        "暱稱",
        value=state.get("nickname", ""),
        placeholder="例如：小明",
    )
    theme = st.text_input(
        "主題",
        value=state.get("theme", ""),
        placeholder="例如：自主學習成果整理",
    )
    target_school = st.text_input(
        "目標校系",
        value=state.get("target_school", ""),
        placeholder="例如：台大資訊工程學系",
    )
    experience = st.text_area(
        "相關經歷",
        value=state.get("experience", ""),
        placeholder="例如：參加程式競賽、完成專題、社團幹部經驗",
        height=120,
    )
    reflection = st.text_area(
        "反思心得",
        value=state.get("reflection", ""),
        placeholder="例如：我從這次經驗中學到……",
        height=120,
    )

    skill_result = state.get("skill_result", "")
    selected_skill = state.get("selected_skill", "")
    request_status = state.get("request_status", "idle")
    skill_request = state.get("skill_request")
    agent_prompt = state.get("agent_prompt", "")
    pending_chat_request = state.get("pending_chat_request")
    slides = state.get("slides", [])

    if skill_result and not slides:
        slides = parse_skill_result_to_slides(skill_result)

    if BUTTON_STATE_KEY not in st.session_state:
        st.session_state[BUTTON_STATE_KEY] = selected_skill or None

    active_skill = st.session_state.get(BUTTON_STATE_KEY)
    active_index = next((index for index, (label, _) in enumerate(SKILL_BUTTONS) if label == active_skill), None)

    st.divider()
    st.markdown("#### 技能快捷按鈕")
    inject_skill_button_style(active_index)
    skill_cols = st.columns(len(SKILL_BUTTONS))
    for index, (label, description) in enumerate(SKILL_BUTTONS):
        if skill_cols[index].button(label, use_container_width=True, key=f"skill_button_{index}"):
            if active_skill == label:
                selected_skill = ""
                request_status = "idle"
                skill_request = None
                agent_prompt = ""
                skill_result = ""
                pending_chat_request = None
                slides = []
                st.session_state[BUTTON_STATE_KEY] = None
            else:
                selected_skill = label
                skill_request = build_skill_request(
                    label,
                    nickname,
                    theme,
                    target_school,
                    experience,
                    reflection,
                )
                agent_prompt = build_agent_prompt(label, description, skill_request)
                request_status = "requested"
                skill_result = ""
                slides = []
                pending_chat_request = {
                    "source": "studio page button",
                    "page": PAGE_NAME,
                    "button_label": label,
                    "prompt": agent_prompt,
                }
                st.session_state[BUTTON_STATE_KEY] = label

            save_page_data(
                PAGE_NAME,
                {
                    "nickname": nickname,
                    "theme": theme,
                    "target_school": target_school,
                    "experience": experience,
                    "reflection": reflection,
                    "selected_skill": selected_skill,
                    "request_status": request_status,
                    "skill_request": skill_request,
                    "agent_prompt": agent_prompt,
                    "skill_result": skill_result,
                    "pending_chat_request": pending_chat_request,
                    "slides": slides,
                },
                shell_root=SHELL_ROOT,
            )
            st.rerun()

    save_page_data(
        PAGE_NAME,
        {
            "nickname": nickname,
            "theme": theme,
            "target_school": target_school,
            "experience": experience,
            "reflection": reflection,
            "selected_skill": selected_skill,
            "request_status": request_status,
            "skill_request": skill_request,
            "agent_prompt": agent_prompt,
            "skill_result": skill_result,
            "pending_chat_request": pending_chat_request,
            "slides": slides,
        },
        shell_root=SHELL_ROOT,
    )

    if skill_result and not slides:
        slides = parse_skill_result_to_slides(skill_result)
        save_page_data(
            PAGE_NAME,
            {
                "nickname": nickname,
                "theme": theme,
                "target_school": target_school,
                "experience": experience,
                "reflection": reflection,
                "selected_skill": selected_skill,
                "request_status": request_status,
                "skill_request": skill_request,
                "agent_prompt": agent_prompt,
                "skill_result": skill_result,
                "pending_chat_request": pending_chat_request,
                "slides": slides,
            },
            shell_root=SHELL_ROOT,
        )

    if slides:
        st.divider()
        st.markdown("#### 簡報內容")
        st.caption("以下內容已根據生成結果拆成可直接編輯的投影片。")

        edited_slides: list[dict] = []
        for index, slide in enumerate(slides, start=1):
            with st.expander(f"第 {index} 頁｜{slide.get('title') or '未命名投影片'}", expanded=True):
                title_value = st.text_input(
                    f"投影片標題 {index}",
                    value=slide.get("title", ""),
                    key=f"slide_title_{index}",
                )
                body_value = st.text_area(
                    f"投影片內文 {index}",
                    value=slide.get("body", ""),
                    key=f"slide_body_{index}",
                    height=100,
                )
                bullets_text = "\n".join(slide.get("bullets", []))
                bullets_value = st.text_area(
                    f"投影片重點 {index}（每行一點）",
                    value=bullets_text,
                    key=f"slide_bullets_{index}",
                    height=140,
                )
                edited_slides.append(
                    {
                        "title": title_value,
                        "body": body_value,
                        "bullets": [line.strip() for line in bullets_value.splitlines() if line.strip()],
                    }
                )

        slides = edited_slides
        save_page_data(
            PAGE_NAME,
            {
                "nickname": nickname,
                "theme": theme,
                "target_school": target_school,
                "experience": experience,
                "reflection": reflection,
                "selected_skill": selected_skill,
                "request_status": request_status,
                "skill_request": skill_request,
                "agent_prompt": agent_prompt,
                "skill_result": skill_result,
                "pending_chat_request": pending_chat_request,
                "slides": slides,
            },
            shell_root=SHELL_ROOT,
        )

    if selected_skill:
        st.divider()
        st.markdown(f"#### 技能請求｜{selected_skill}")
        if request_status == "requested":
            st.info("已建立 skill request，右欄會自動送出對應需求給 Agent。")
        elif request_status == "done":
            st.success("skill workflow 已完成。")
        elif request_status == "error":
            st.error("skill workflow 執行失敗，請檢查 Agent 回覆或 request 內容。")
        else:
            st.caption("目前尚未送出 skill request。")

        if skill_request:
            st.markdown("**結構化 Skill Request**")
            st.json(skill_request)

        if agent_prompt:
            st.markdown("**Agent Prompt**")
            st.code(agent_prompt, language="text")

        if skill_result:
            st.markdown("**Skill Result**")
            st.markdown(skill_result)

    st.divider()
    st.markdown("#### 給 Agent 的摘要")
    extra = format_extra_context(
        PAGE_NAME,
        共享資料檔=str(shared_data_path(PAGE_NAME, shell_root=SHELL_ROOT)),
        左欄暱稱=nickname or "（未填）",
        左欄主題=theme or "（未填）",
        左欄目標校系=target_school or "（未填）",
        左欄相關經歷=experience or "（未填）",
        左欄反思心得=reflection or "（未填）",
        左欄已選技能=selected_skill or "（未選擇）",
        skill請求狀態=request_status,
        agent提示=agent_prompt or "（尚未建立）",
    )
    st.code(extra, language="text")
    return extra


page_shell(
    "學習歷程製作",
    "整理學習歷程主題、目標校系、經歷與反思，並快速產出簡報規劃結果。",
    render_main,
    page_name=PAGE_NAME,
)
