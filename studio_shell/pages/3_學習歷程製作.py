from __future__ import annotations

import json
import re
import sys
import time
import uuid
from pathlib import Path

import streamlit as st

try:
    import markdown2
except ImportError:  # pragma: no cover - optional dependency fallback
    markdown2 = None

try:
    from weasyprint import HTML
except ImportError:  # pragma: no cover - optional dependency fallback
    HTML = None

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
UPLOAD_ROOT = PROJECT_ROOT / "public" / "uploads"
PRESENT_ROOT = PROJECT_ROOT / "public" / "presentations"
REQUEST_TIMEOUT_HINT_SECONDS = 45
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
PRESENT_ROOT.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="學習歷程製作", page_icon="📘", layout="wide")
inject_style()

TOPIC_OPTIONS = [
    "課程學習成果",
    "多元表現",
    "多元表現綜整心得",
    "學系歷程自述",
]

TOPIC_DESCRIPTIONS = {
    "課程學習成果": "呈現課程中的探究、實作、成果與反思，適合整理專題、報告、研究與課堂延伸作品。",
    "多元表現": "呈現社團、競賽、服務、營隊或其他非課堂經驗，強調角色、行動與能力成長。",
    "多元表現綜整心得": "把多段經驗整理成同一主軸，說明你累積了哪些能力、特質與選系方向。",
    "學系歷程自述": "整理你的興趣來源、選系動機、高中反思與未來規劃，建立完整自我敘事。",
}

CATEGORY_FIELD_DEFS = {
    "課程學習成果": [
        ("課程名稱", "這份成果對應的課程或主題名稱。"),
        ("主題背景", "這份學習成果來自什麼課程情境或問題意識？"),
        ("學習動機", "你為什麼想做這個題目？最初在意的是什麼？"),
        ("探究過程", "你做了哪些步驟？使用什麼方法、工具或資料？"),
        ("成果", "最後完成了什麼？有沒有具體作品、數據或結論？"),
        ("反思", "你從中學到什麼？下次會怎麼做得更好？"),
    ],
    "多元表現": [
        ("活動名稱", "這段經驗是什麼活動、計畫或任務？"),
        ("參與角色", "你在其中擔任什麼角色？負責什麼？"),
        ("參與原因", "你為什麼決定參加？期待獲得什麼？"),
        ("執行內容", "實際做了哪些事？有哪些合作、規劃或執行細節？"),
        ("學到的能力", "你在過程中學會了哪些能力？"),
        ("自我成長", "這段經驗如何改變你的想法、態度或習慣？"),
    ],
    "多元表現綜整心得": [
        ("綜整主軸", "你想用哪一條主軸串起不同經驗？"),
        ("重要經驗", "有哪些關鍵經驗最能代表這條主軸？"),
        ("共通能力", "這些經驗共同培養了哪些能力？"),
        ("個人特質", "你想讓審查者看到哪些個人特質？"),
        ("統整反思", "回頭看這些經驗，你最大的收穫是什麼？"),
        ("與科系連結", "這些累積如何連到你想申請的科系？"),
    ],
    "學系歷程自述": [
        ("就讀動機", "你為什麼想申請這個科系？"),
        ("興趣來源", "你的興趣是從哪些課程、活動或經驗開始的？"),
        ("高中學習反思", "高中三年中，你對學習有什麼重要反思？"),
        ("未來學習規劃", "進入大學後，你想優先學什麼、做什麼？"),
        ("生涯發展方向", "未來你希望往哪些領域發展？"),
    ],
}

GUIDE_QUESTIONS = {
    "背景": ["這段經驗來自什麼課程、活動或情境？", "當時的具體情境是什麼？"],
    "動機": ["你為什麼選擇這個主題？", "一開始最想解決或理解什麼？"],
    "過程": ["你實際做了哪些事？", "使用了哪些方法、工具、合作或資料查找方式？"],
    "困難": ["過程中最卡的地方是什麼？", "你怎麼調整或解決？"],
    "成果": ["最後完成了什麼？", "有沒有具體作品、數據、表現或結論？"],
    "反思": ["這段經驗讓你學到什麼？", "有哪些地方做得好？哪些可以再改進？"],
    "延伸": ["這段經驗和申請科系有什麼關係？", "未來你想怎麼深化？"],
}

SLIDE_FORMATS = {
    "橫式 (16:9)": {
        "width": "1280px",
        "height": "720px",
        "page_css": "@page { size: 16in 9in; margin: 0.5in; }",
    },
    "直式 (A4)": {
        "width": "210mm",
        "height": "297mm",
        "page_css": "@page { size: A4 portrait; margin: 12mm; }",
    },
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

        slides.append({"title": title, "body": "\n".join(body_lines).strip(), "bullets": bullets})

    return slides


def save_uploaded_file(uploaded_file) -> str:
    suffix = Path(uploaded_file.name).suffix or ".png"
    filename = f"{uuid.uuid4().hex}{suffix}"
    target = UPLOAD_ROOT / filename
    target.write_bytes(uploaded_file.getbuffer())
    return str(target.relative_to(PROJECT_ROOT / "public")).replace("\\", "/")


def build_summary(topic: str, fields: list[tuple[str, str]], inputs: dict[str, str]) -> str:
    outline = [f"**主題摘要**：{topic}"]

    content_context = []
    result_reflection = []
    department_link = []

    for field, _ in fields:
        value = inputs.get(field, "").strip()
        if not value:
            continue

        if field in {"課程名稱", "活動名稱", "綜整主軸", "就讀動機", "主題背景", "重要經驗", "興趣來源"}:
            content_context.append(f"- {field}：{value}")
        elif field in {"成果", "反思", "學到的能力", "自我成長", "統整反思", "高中學習反思"}:
            result_reflection.append(f"- {field}：{value}")
        elif field in {"與科系連結", "未來學習規劃", "生涯發展方向"}:
            department_link.append(f"- {field}：{value}")
        else:
            content_context.append(f"- {field}：{value}")

    outline.append("**內容脈絡**\n" + ("\n".join(content_context) if content_context else "- 尚未填寫"))
    outline.append("**成果與反思**\n" + ("\n".join(result_reflection) if result_reflection else "- 尚未填寫"))
    outline.append("**科系連結**\n" + ("\n".join(department_link) if department_link else "- 尚未填寫"))
    return "\n\n".join(outline)


def build_agent_prompt(topic: str, slide_format: str, fields: list[tuple[str, str]], inputs: dict[str, str], summary: str) -> str:
    field_lines: list[str] = []
    for field, _ in fields:
        text_value = inputs.get(field, "").strip() or "（未填）"
        image_value = inputs.get(f"{field}__image", "").strip() or "（無附件）"
        field_lines.append(f"- {field}：{text_value}")
        field_lines.append(f"- {field}附件：{image_value}")

    return (
        "請使用 create-slide skill，根據以下學習歷程內容產出 Markdown 投影片草稿。\n\n"
        f"頁面：{PAGE_NAME}\n"
        f"簡報格式：{slide_format}\n"
        f"主題：{topic}\n\n"
        "產出要求：\n"
        "1. 請整理為適合審查者閱讀的投影片結構。\n"
        "2. 內容需包含：主題摘要、內容脈絡、成果與反思、科系連結。\n"
        "3. 若某欄位有附件，請在對應投影片中保留插圖位置並引用該圖片路徑。\n"
        "4. 每頁請使用 `## 標題` 開頭，後面接內文與條列重點。\n\n"
        f"摘要：\n{summary}\n\n"
        "欄位資料：\n"
        + "\n".join(field_lines)
    )


def build_presentation_html(slides: list[dict], slide_format: str) -> str:
    fmt = SLIDE_FORMATS[slide_format]
    sections: list[str] = []
    for slide in slides:
        bullets_html = "".join(f"<li>{bullet}</li>" for bullet in slide.get("bullets", []))
        body_html = f"<p>{slide.get('body', '').replace(chr(10), '<br>')}</p>" if slide.get("body") else ""
        sections.append(
            """
            <section class="slide">
                <h2>{title}</h2>
                {body}
                {bullets}
            </section>
            """.format(
                title=slide.get("title", "未命名投影片"),
                body=body_html,
                bullets=f"<ul>{bullets_html}</ul>" if bullets_html else "",
            )
        )

    return f"""
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
    <meta charset="utf-8">
    <style>
        {fmt['page_css']}
        body {{
            margin: 0;
            padding: 24px;
            font-family: "Noto Sans TC", Arial, sans-serif;
            background: #f8fafc;
            color: #0f172a;
        }}
        .deck {{
            display: grid;
            gap: 24px;
        }}
        .slide {{
            width: {fmt['width']};
            min-height: {fmt['height']};
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.08);
            box-sizing: border-box;
            page-break-after: always;
        }}
        .slide h2 {{
            margin: 0 0 20px;
            font-size: 2rem;
            color: #1d4ed8;
        }}
        .slide p, .slide li {{
            font-size: 1.05rem;
            line-height: 1.8;
        }}
        .slide ul {{
            padding-left: 1.5rem;
        }}
    </style>
</head>
<body>
    <main class="deck">
        {''.join(sections)}
    </main>
</body>
</html>
"""


def render_open_slide_notice() -> None:
    st.info(
        "**Open-slide 已啟用**：這裡不是單純文字編輯器。系統會把你填寫的內容與附件整理成投影片結構，"
        "協助分頁、排版、生成簡報草稿，並保留後續修改空間。"
    )


def render_main() -> str:
    state = load_page_data(PAGE_NAME, shell_root=SHELL_ROOT)
    topic = state.get("topic", TOPIC_OPTIONS[0])
    slide_format = state.get("slide_format", "橫式 (16:9)")
    inputs = state.get("inputs", {})
    skill_result = state.get("skill_result", "")
    slides = state.get("slides", [])
    request_status = state.get("request_status", "idle")
    request_started_at = float(state.get("request_started_at", 0) or 0)
    selected_skill = state.get("selected_skill", "")
    agent_prompt = state.get("agent_prompt", "")
    skill_request = state.get("skill_request")
    pending_chat_request = state.get("pending_chat_request")
    presentation_path = state.get("presentation_path", "")
    presentation_file_uri = state.get("presentation_file_uri", "")
    pdf_path = state.get("pdf_path", "")
    pdf_file_uri = state.get("pdf_file_uri", "")

    elapsed_seconds = 0
    if request_status == "requested" and request_started_at > 0:
        elapsed_seconds = max(0, int(time.time() - request_started_at))

    st.markdown("#### 學習歷程製作")
    render_open_slide_notice()

    left_col, right_col = st.columns([1.45, 1], gap="large")

    with left_col:
        topic = st.selectbox("第一階段｜選擇主題", TOPIC_OPTIONS, index=TOPIC_OPTIONS.index(topic))
        st.caption(TOPIC_DESCRIPTIONS[topic])

        slide_format = st.radio(
            "簡報格式",
            options=list(SLIDE_FORMATS.keys()),
            index=list(SLIDE_FORMATS.keys()).index(slide_format),
            horizontal=True,
        )

        st.markdown("#### 第二階段｜建立內容脈絡")
        for question in [
            "你想呈現的是哪一段學習經驗？",
            "這份內容想讓審查者看到你的哪一種能力？",
            "這個主題和你的科系興趣有什麼關聯？",
        ]:
            st.markdown(f"- {question}")

        st.markdown("#### 第三階段｜逐步整理內容")
        fields = CATEGORY_FIELD_DEFS[topic]
        for field, helper in fields:
            with st.container(border=True):
                st.markdown(f"**{field}**")
                st.caption(helper)
                current_value = inputs.get(field, "")
                updated_value = st.text_area(field, value=current_value, key=f"field_{field}", height=100, label_visibility="collapsed")
                inputs[field] = updated_value

                if len(updated_value.strip()) < 18 and updated_value.strip():
                    st.warning("內容偏短，可以再補充：你當時為什麼這樣做？最困難的是哪一步？")

                uploaded = st.file_uploader(
                    f"{field}附件（可放圖片並加入簡報）",
                    type=["png", "jpg", "jpeg", "webp"],
                    key=f"upload_{field}",
                )
                if uploaded is not None:
                    relative_path = save_uploaded_file(uploaded)
                    inputs[f"{field}__image"] = relative_path

                image_value = inputs.get(f"{field}__image", "")
                if image_value:
                    st.caption(f"已附加圖片：`{image_value}`")

        st.markdown("#### 提問式引導")
        guide_tabs = st.tabs(list(GUIDE_QUESTIONS.keys()))
        for tab, section in zip(guide_tabs, GUIDE_QUESTIONS.keys(), strict=False):
            with tab:
                for question in GUIDE_QUESTIONS[section]:
                    st.markdown(f"- {question}")

        summary = build_summary(topic, fields, inputs)

        if request_status == "requested":
            st.info(
                f"正在整理並送交 Agent 產生簡報，已等待約 {elapsed_seconds} 秒。"
                if elapsed_seconds
                else "正在整理並送交 Agent 產生簡報，請稍候。"
            )
            if elapsed_seconds >= REQUEST_TIMEOUT_HINT_SECONDS:
                st.warning(
                    "處理時間較久，可能是右側 Agent 尚未完成、尚未啟用，或目前回應較慢。"
                    "可先查看右側是否仍顯示「正在處理頁面請求…」。"
                )

        if st.button("生成學系歷程內容 / 轉成簡報", type="primary", use_container_width=True):
            skill_request = {
                "requested": True,
                "skill_name": "create-slide",
                "button_label": "生成學系歷程內容 / 轉成簡報",
                "page": PAGE_NAME,
                "inputs": {
                    "topic": topic,
                    "slide_format": slide_format,
                    "fields": inputs,
                    "summary": summary,
                },
            }
            agent_prompt = build_agent_prompt(topic, slide_format, fields, inputs, summary)
            page_request = {
                "source": "studio page button",
                "page": PAGE_NAME,
                "button_label": "生成學系歷程內容 / 轉成簡報",
                "prompt": agent_prompt,
            }

            chat_history = st.session_state.setdefault("studio_chat_history", [])
            chat_history.append(("user", "【頁面操作】生成學系歷程內容 / 轉成簡報"))
            chat_history.append(("assistant", "正在處理頁面請求…"))
            st.session_state["studio_active_page_request"] = page_request
            st.session_state["studio_pending_page_request"] = page_request

            state.update(
                {
                    "topic": topic,
                    "slide_format": slide_format,
                    "inputs": inputs,
                    "summary": summary,
                    "selected_skill": "create-slide",
                    "request_status": "requested",
                    "request_started_at": time.time(),
                    "skill_request": skill_request,
                    "agent_prompt": agent_prompt,
                    "skill_result": "",
                    "slides": [],
                    "presentation_path": "",
                    "presentation_file_uri": "",
                    "pdf_path": "",
                    "pdf_file_uri": "",
                    "pending_chat_request": page_request,
                }
            )
            save_page_data(PAGE_NAME, state, shell_root=SHELL_ROOT)
            st.rerun()

        st.markdown("#### Open-slide 用途說明")
        st.markdown(
            """
- 把使用者輸入的內容整理成投影片式結構
- 協助快速產出簡報頁面配置
- 依照主題自動分段，保留後續修改彈性
- 可將學習歷程內容轉成更適合展示與審查閱讀的版面
"""
        )

    with right_col:
        with st.expander("目前整理出的內容摘要", expanded=True):
            st.markdown(summary)

        if selected_skill:
            st.markdown("#### 目前流程狀態")
            status_map = {
                "idle": "尚未送出簡報請求。",
                "requested": "已建立 Open-slide 請求，等待 Agent 產出。",
                "done": "已完成簡報內容產出。",
                "error": "簡報產出失敗，請檢查內容或重新送出。",
            }
            st.caption(status_map.get(request_status, request_status))
            if request_status == "requested":
                st.caption(
                    f"目前已等待 {elapsed_seconds} 秒。"
                    if elapsed_seconds
                    else "已送出請求，等待 Agent 接手。"
                )
                if elapsed_seconds >= REQUEST_TIMEOUT_HINT_SECONDS:
                    st.warning("超過 45 秒仍未完成，建議檢查右側 Agent 是否已啟用。")

        with st.expander("固定格式 Prompt", expanded=False):
            st.code(agent_prompt or "尚未建立", language="text")

        if skill_request:
            with st.expander("Skill Request", expanded=False):
                st.json(skill_request)

    if skill_result and not slides:
        slides = parse_skill_result_to_slides(skill_result)
        if slides:
            html_content = build_presentation_html(slides, slide_format)
            presentation_id = uuid.uuid4().hex
            html_path = PRESENT_ROOT / f"{presentation_id}.html"
            html_path.write_text(html_content, encoding="utf-8")

            pdf_output = ""
            pdf_uri = ""
            if HTML is not None:
                pdf_path_obj = PRESENT_ROOT / f"{presentation_id}.pdf"
                HTML(string=html_content).write_pdf(str(pdf_path_obj))
                pdf_output = str(pdf_path_obj)
                pdf_uri = pdf_path_obj.as_uri()

            state.update(
                {
                    "slides": slides,
                    "presentation_path": str(html_path),
                    "presentation_file_uri": html_path.as_uri(),
                    "pdf_path": pdf_output,
                    "pdf_file_uri": pdf_uri,
                    "request_status": "done",
                    "request_started_at": 0,
                }
            )
            save_page_data(PAGE_NAME, state, shell_root=SHELL_ROOT)
            presentation_path = str(html_path)
            presentation_file_uri = html_path.as_uri()
            pdf_path = pdf_output
            pdf_file_uri = pdf_uri

    if state.get("slides"):
        st.divider()
        st.markdown("#### 可直接放入簡報的段落")
        for index, slide in enumerate(state["slides"], start=1):
            with st.expander(f"第 {index} 頁｜{slide.get('title') or '未命名投影片'}", expanded=index == 1):
                st.text_input("投影片標題", value=slide.get("title", ""), key=f"slide_title_{index}")
                st.text_area("投影片內文", value=slide.get("body", ""), key=f"slide_body_{index}", height=120)
                st.text_area(
                    "投影片重點（每行一點）",
                    value="\n".join(slide.get("bullets", [])),
                    key=f"slide_bullets_{index}",
                    height=120,
                )

    if presentation_path:
        st.divider()
        st.markdown("#### 簡報輸出")
        st.success("已在本地產生簡報檔案。")
        st.code(presentation_path, language="text")
        if presentation_file_uri:
            st.markdown(f"- 本地檔案網址：`{presentation_file_uri}`")

        html_preview = Path(presentation_path)
        if html_preview.exists():
            st.components.v1.html(html_preview.read_text(encoding="utf-8"), height=720, scrolling=True)

        if pdf_path:
            pdf_file = Path(pdf_path)
            if pdf_file.exists():
                with pdf_file.open("rb") as handle:
                    st.download_button(
                        "下載 PDF",
                        data=handle.read(),
                        file_name=pdf_file.name,
                        mime="application/pdf",
                    )
                st.markdown(f"- PDF 本地檔案網址：`{pdf_file_uri}`")
        elif HTML is None:
            st.warning("目前尚未安裝 `weasyprint`，因此只產生 HTML 簡報。")

    if markdown2 is None:
        st.warning("建議安裝 `markdown2`，否則若 Agent 回傳非標準格式時，簡報轉換能力會較受限。")

    state.update(
        {
            "topic": topic,
            "slide_format": slide_format,
            "inputs": inputs,
            "summary": summary,
            "selected_skill": selected_skill,
            "request_status": state.get("request_status", request_status),
            "request_started_at": state.get("request_started_at", request_started_at),
            "skill_request": skill_request,
            "agent_prompt": agent_prompt,
            "pending_chat_request": pending_chat_request,
        }
    )
    save_page_data(PAGE_NAME, state, shell_root=SHELL_ROOT)

    extra = format_extra_context(
        PAGE_NAME,
        共享資料檔=str(shared_data_path(PAGE_NAME, shell_root=SHELL_ROOT)),
        主題=topic,
        簡報格式=slide_format,
        目前摘要=summary,
        簡報輸出位置=presentation_path or "（尚未產生）",
        簡報檔案網址=presentation_file_uri or "（尚未產生）",
    )
    st.divider()
    st.markdown("#### 給 Agent 的摘要")
    st.code(extra, language="text")
    return extra


page_shell(
    "學習歷程製作",
    "用引導式提問整理學習歷程，並整合 Open-slide 生成可展示的簡報草稿。",
    render_main,
    page_name=PAGE_NAME,
)
