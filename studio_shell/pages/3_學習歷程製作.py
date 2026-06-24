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

# ─── Style presets (mapped to create-slide aesthetic directions) ─────────────
# 6 個 preset 對應 my-slide/themes/ 下的 6 份 theme bundle,
# 欄位擴充為 12 個,以便左欄 2×3 卡片網格直接讀取。
STYLE_PRESETS = [
    {
        "id": "editorial-paper",
        "label": "紙本文藝 · 留白雅致",
        "vibe": "暖白底 / 墨黑字 / 赭紅 accent + 襯線 display + 細節小圖示",
        "best_for": "課程學習成果 · 學系歷程自述 · 偏人文/敘事型內容",
        "design_hint": (
            "palette: bg=#f6f1e8, text=#1a1a1a, accent=#b34a2f; "
            "fonts: display=Playfair Display 或 Noto Serif TC; "
            "body=Noto Sans TC; motif=紙紋留白、細引號、章節頁碼"
        ),
        # ── 卡片網格用 metadata ──
        "swatch": ("#f6f1e8", "#1a1a1a", "#b34a2f"),
        "text_color": "#1a1a1a",
        "typography_vibe": "Playfair Display · 襯線",
        "motif": "紙紋留白 · 細引號 · 章節頁碼",
        "motion": "subtle",
        "dark": False,
        "theme_md": "themes/editorial-paper.md",
    },
    {
        "id": "neon-night",
        "label": "深色夜景 · 霓虹光暈",
        "vibe": "近黑底 / 米白字 / 青藍或琥珀霓虹 accent + 大尺寸 display sans + 漸層光暈",
        "best_for": "多元表現 · 競賽 · 營隊 · 任何想展現熱血/現代感的內容",
        "design_hint": (
            "palette: bg=#0c0c14, text=#f4ecdc, accent=#ff6b35; "
            "fonts: display=Inter; body=Inter; motif=dotted grid、霓虹光暈、cone gradient"
        ),
        "swatch": ("#0c0c14", "#f4ecdc", "#ff6b35"),
        "text_color": "#f4ecdc",
        "typography_vibe": "Inter · 900 weight",
        "motif": "dotted grid · 霓虹 halo · mono 標籤",
        "motion": "subtle",
        "dark": True,
        "theme_md": "themes/neon-night.md",
    },
    {
        "id": "soft-pastel",
        "label": "暖陽配色 · 插畫手感",
        "vibe": "米黃 / 焦糖 / 鼠尾草綠 + 圓潤 sans + 幾何插畫 icon",
        "best_for": "服務學習 · 社團 · 任何想營造溫暖親和的內容",
        "design_hint": (
            "palette: bg=#fbf3e4, text=#3a2a1f, accent=#7a9e6a; "
            "fonts: display=Quicksand / Noto Sans TC Rounded; "
            "body=Noto Sans TC; motif=圓角卡片、手繪 icon、貼紙感"
        ),
        "swatch": ("#fbf3e4", "#3a2a1f", "#7a9e6a"),
        "text_color": "#3a2a1f",
        "typography_vibe": "Quicksand · 圓潤 sans",
        "motif": "圓角卡 · 蜜桃橘 blob · 貼紙感",
        "motion": "subtle",
        "dark": False,
        "theme_md": "themes/soft-pastel.md",
    },
    {
        "id": "blueprint-doc",
        "label": "藍圖文件 · 技術手冊感",
        "vibe": "淺藍格底 / 鋼藍字 / 琥珀 accent + 等寬標題 + schematic 框架",
        "best_for": "程式/實作類課程學習成果 · 工程相關科系申請",
        "design_hint": (
            "palette: bg=#eef3fa, text=#0f2a4a, accent=#d97706; "
            "fonts: display=JetBrains Mono; body=Inter; motif=藍圖格線、規格標註、code block"
        ),
        "swatch": ("#eef3fa", "#0f2a4a", "#d97706"),
        "text_color": "#0f2a4a",
        "typography_vibe": "JetBrains Mono · 等寬",
        "motif": "藍圖格線 · SPEC 標籤 · code block",
        "motion": "subtle",
        "dark": False,
        "theme_md": "themes/blueprint-doc.md",
    },
    {
        "id": "academic-clean",
        "label": "學術簡約 · 大學申請標準",
        "vibe": "純白底 / 深灰字 / 校徽藍 accent + 襯線 display + 編輯式排版",
        "best_for": "學系歷程自述 · 綜整心得 · 想走正式/穩重路線的內容",
        "design_hint": (
            "palette: bg=#ffffff, text=#1f2937, accent=#1e3a8a; "
            "fonts: display=Noto Serif TC; body=Noto Sans TC; "
            "motif=清晰層級、編輯設計、citation-style footer"
        ),
        "swatch": ("#ffffff", "#1f2937", "#1e3a8a"),
        "text_color": "#1f2937",
        "typography_vibe": "Noto Serif TC · 編輯式",
        "motif": "細灰線 · citation footer · 靜態版面",
        "motion": "static",
        "dark": False,
        "theme_md": "themes/academic-clean.md",
    },
    {
        "id": "terminal-dev",
        "label": "終端機 · 開發者風格",
        "vibe": "深綠底 / 螢幕綠字 / 琥珀 prompt + 純等寬 + ASCII 框線",
        "best_for": "資訊工程 · 駭客松 · Side project · 任何想用程式碼說話的內容",
        "design_hint": (
            "palette: bg=#0d1117, text=#c9d1d9, accent=#7ee787; "
            "fonts: 全部 JetBrains Mono 等寬; "
            "motif=ASCII 框線、prompt 行、terminal log、dotted caret"
        ),
        "swatch": ("#0d1117", "#c9d1d9", "#7ee787"),
        "text_color": "#c9d1d9",
        "typography_vibe": "JetBrains Mono · 全 mono",
        "motif": "ASCII 框線 · prompt · log 行",
        "motion": "subtle",
        "dark": True,
        "theme_md": "themes/terminal-dev.md",
    },
]

# ─── Narrative templates (referenced from /create-slide) ──────────────────────
NARRATIVE_TEMPLATES = {
    "三段式(背景→探究→反思)": {
        "best_for": ["課程學習成果"],
        "structure": [
            "Cover｜主題 / 課程 / 期間",
            "背景｜為什麼選這個主題 · 課堂脈絡 · 問題意識",
            "探究｜做了哪些步驟 · 用了什麼方法/工具/資料",
            "成果｜完成的作品/數據/結論",
            "反思｜學到什麼 · 遇到的困難 · 下次會怎麼調整",
            "科系連結｜這個經驗如何連到未來學習方向",
        ],
    },
    "STAR 結構(Situation/Task/Action/Result)": {
        "best_for": ["多元表現", "多元表現綜整心得"],
        "structure": [
            "Cover｜活動 / 角色 / 期間",
            "Situation｜事件背景 · 為什麼參與",
            "Task｜你被賦予的任務或角色",
            "Action｜你實際做了哪些事 · 用了什麼方法",
            "Result｜具體成果 / 量化數字 / 他人回饋",
            "Reflection｜這個經驗帶來的能力與特質",
        ],
    },
    "5W1H 自述": {
        "best_for": ["學系歷程自述", "多元表現綜整心得"],
        "structure": [
            "Cover｜姓名 / 申請科系 / 一句話定位",
            "Who｜你是誰 · 三個關鍵特質",
            "Why｜為什麼想讀這個科系",
            "What｜你做過哪些關鍵學習/活動",
            "When/Where｜時間軸與場域",
            "How｜你怎麼做到 · 用了什麼方法",
            "未來規劃｜進入大學後想優先學什麼",
        ],
    },
    "學習歷程三層次(知識/技能/態度)": {
        "best_for": ["多元表現綜整心得", "學系歷程自述"],
        "structure": [
            "Cover｜綜整主軸",
            "知識｜學到哪些學科知識 / 概念",
            "技能｜培養了哪些可遷移的硬技能 / 軟實力",
            "態度｜展現了哪些價值觀 / 性格特質",
            "關鍵轉折｜讓你決定申請此科系的契機",
            "未來行動｜進入大學後想優先做什麼",
        ],
    },
}

PAGE_COUNT_PRESETS = ["3–5 頁(短)", "6–10 頁(標準)", "11–20 頁(深度)"]
DENSITY_PRESETS = ["minimal", "light", "standard", "dense"]
MOTION_PRESETS = ["static", "subtle", "rich"]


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


# ─── 8 段學習歷程自述的欄位映射表 ──────────────────────────────────────────
# 對齊「大學個人申請學習歷程自述」常見 8 段規格。
# 字段依主題動態挑選,但骨架固定,讓 /create-slide skill 與 Agent 都能預期結構。
SUMMARY_SECTIONS = {
    "課程學習成果": {
        "summary": ["課程名稱", "主題背景"],
        "動機": ["學習動機"],
        "過程": ["探究過程"],
        "困難": ["探究過程", "反思"],  # 反思中帶出困難
        "成果": ["成果"],
        "反思": ["反思"],
        "連結": [],
        "標籤": ["課程名稱", "主題背景"],
    },
    "多元表現": {
        "summary": ["活動名稱"],
        "動機": ["參與原因"],
        "過程": ["執行內容"],
        "困難": ["執行內容", "自我成長"],
        "成果": ["學到的能力", "自我成長"],
        "反思": ["自我成長"],
        "連結": [],
        "標籤": ["活動名稱"],
    },
    "多元表現綜整心得": {
        "summary": ["綜整主軸"],
        "動機": ["綜整主軸", "重要經驗"],
        "過程": ["重要經驗", "共通能力"],
        "困難": ["重要經驗", "統整反思"],
        "成果": ["共通能力", "個人特質"],
        "反思": ["統整反思"],
        "連結": ["與科系連結"],
        "標籤": ["綜整主軸", "個人特質"],
    },
    "學系歷程自述": {
        "summary": ["就讀動機"],
        "動機": ["就讀動機", "興趣來源"],
        "過程": ["興趣來源", "高中學習反思"],
        "困難": ["高中學習反思"],
        "成果": ["高中學習反思"],
        "反思": ["高中學習反思", "未來學習規劃"],
        "連結": ["未來學習規劃", "生涯發展方向"],
        "標籤": ["就讀動機", "興趣來源", "未來學習規劃"],
    },
}

# 8 段小標題(對應大學個人申請學習歷程自述的常見結構)
SUMMARY_HEADINGS = [
    ("一句話摘要", "summary"),
    ("動機 / 為什麼開始", "動機"),
    ("探究過程（具體步驟）", "過程"),
    ("困難與突破", "困難"),
    ("成果（量化）", "成果"),
    ("反思", "反思"),
    ("與報考科系連結", "連結"),
    ("關鍵詞標籤", "標籤"),
]


def _gather_fields(fields: list[tuple[str, str]], inputs: dict[str, str], section_keys: list[str]) -> str:
    """從 fields 與 inputs 中,挑出對應 section 的欄位,組出該段的內容。"""
    lines: list[str] = []
    seen: set[str] = set()
    for section_key in section_keys:
        for field, _ in fields:
            if field in seen:
                continue
            if section_key in SUMMARY_SECTIONS.get(topic_for_summary(), {}).get(field, [field]):
                pass  # 該欄位在該段,但不直接用,改走 topic_for_summary
            value = inputs.get(field, "").strip()
            if not value:
                continue
            if field in section_keys or True:
                # 主題映射表控制:若 section_key 在該欄位對應的 sections 內,才收
                if _field_belongs_to_section(field, section_key):
                    if field not in seen:
                        lines.append(f"- **{field}**：{value}")
                        seen.add(field)
    return "\n".join(lines) if lines else ""


def _field_belongs_to_section(field: str, section_key: str) -> bool:
    """檢查該欄位在當前主題下,是否屬於給定的小節(section_key)。"""
    topic = topic_for_summary()
    sections = SUMMARY_SECTIONS.get(topic, {})
    for key, fields in sections.items():
        if field in fields and key == section_key:
            return True
    return False


def topic_for_summary() -> str:
    """從 st.session_state 讀當前主題(給 _field_belongs_to_section 等 helper 用)。"""
    try:
        return st.session_state.get("portfolio_topic", TOPIC_OPTIONS[0])
    except Exception:
        return TOPIC_OPTIONS[0]


def _style_preset_by_id(style_id: str) -> dict | None:
    return next((p for p in STYLE_PRESETS if p["id"] == style_id), None)


def _on_style_card_click(style_id: str) -> None:
    """Streamlit 1.x 沒有原生 clickable card,我們用 st.feedback 或 callback 模擬。
    實際做法:把 style_id 寫回 session_state,讓外面 selectbox 偵測變更後重渲染。"""
    st.session_state["portfolio_style_id_pending"] = style_id


def _render_style_card_grid() -> None:
    """2×3 風格卡片網格,點選卡片 → 把 style_id 寫回 session_state。"""
    # 確保目前生效的 style_id 在 session_state 內
    if "portfolio_style_id" not in st.session_state:
        st.session_state["portfolio_style_id"] = STYLE_PRESETS[0]["id"]
    if "portfolio_style_id_pending" in st.session_state:
        # 卡片被點選 → 套用
        st.session_state["portfolio_style_id"] = st.session_state.pop("portfolio_style_id_pending")

    # 用 2×3 grid 排版
    rows = [STYLE_PRESETS[i : i + 2] for i in range(0, len(STYLE_PRESETS), 2)]
    for row in rows:
        cols = st.columns(2, gap="small")
        for col, preset in zip(cols, row):
            with col:
                _render_style_card(preset)


def _render_style_card(preset: dict) -> None:
    """渲染單張風格卡片(swatch + 名稱 + vibe + 點選鈕)。"""
    is_active = st.session_state.get("portfolio_style_id") == preset["id"]
    bg, text, accent = preset.get("swatch", ("#ffffff", "#1f2937", "#3b82f6"))
    dark = preset.get("dark", False)
    text_color = "#ffffff" if dark else text
    caption_color = "rgba(255,255,255,0.7)" if dark else "rgba(0,0,0,0.55)"

    border = f"2px solid {accent}" if is_active else "1px solid rgba(127,127,127,0.25)"

    # swatch HTML(左到右 3 色塊 + 文字)
    swatch_html = (
        f"<div style='display:flex;height:32px;width:100%;border-radius:6px;overflow:hidden;"
        f"border:1px solid rgba(0,0,0,0.08);'>"
        f"<div style='flex:1;background:{bg};'></div>"
        f"<div style='flex:1;background:{text};'></div>"
        f"<div style='flex:1;background:{accent};'></div>"
        f"</div>"
    )

    html = f"""
    <div style="
        background:{bg};
        color:{text_color};
        border:{border};
        border-radius:14px;
        padding:18px 18px 14px 18px;
        margin-bottom:8px;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    ">
      <div style="font-weight:700;font-size:1.05rem;margin-bottom:6px;">{preset['label']}</div>
      {swatch_html}
      <div style="font-size:0.82rem;color:{caption_color};margin-top:8px;line-height:1.45;">
        {preset['vibe']}
      </div>
      <div style="font-size:0.74rem;color:{caption_color};margin-top:6px;line-height:1.45;">
        <b>字體</b>:{preset.get('typography_vibe','—')}<br/>
        <b>motif</b>:{preset.get('motif','—')}
      </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
    btn_label = "✅ 已選" if is_active else "採用此風格"
    if st.button(btn_label, key=f"style_card_{preset['id']}", use_container_width=True):
        _on_style_card_click(preset["id"])
        st.rerun()


def build_summary(topic: str, fields: list[tuple[str, str]], inputs: dict[str, str]) -> str:
    """8 段式學習歷程自述,對齊大學個人申請常見規格。

    段落順序:一句話摘要 / 動機 / 探究過程(步驟) / 困難與突破 /
              成果(量化) / 反思 / 與報考科系連結 / 關鍵詞標籤
    """
    # 把當前主題放進 session,讓 _field_belongs_to_section 在外部 helper 內讀得到
    st.session_state["portfolio_topic"] = topic

    out: list[str] = []
    out.append(f"# 學習歷程自述 — {topic}")
    out.append("")

    sections_for_topic = SUMMARY_SECTIONS.get(topic, {})
    for heading, section_key in SUMMARY_HEADINGS:
        out.append(f"## {heading}")
        relevant_fields = sections_for_topic.get(section_key, [])
        body_lines: list[str] = []
        for field, _ in fields:
            value = inputs.get(field, "").strip()
            if not value:
                continue
            # 該欄位是否屬於此小節
            belongs = False
            for key, fields_list in sections_for_topic.items():
                if field in fields_list and key == section_key:
                    belongs = True
                    break
            if belongs:
                body_lines.append(f"- **{field}**：{value}")

        if section_key == "標籤":
            # 標籤段:用「#關鍵詞」呈現
            tags: list[str] = []
            for field, _ in fields:
                value = inputs.get(field, "").strip()
                if not value:
                    continue
                # 簡單從字串中抽取可能的名詞短語
                for token in re.split(r"[、,。\s;；\n]+", value):
                    token = token.strip()
                    if 2 <= len(token) <= 12 and not token.isdigit():
                        tags.append(f"`{token}`")
            # 加上主題與適用科系
            tags.append(f"`{topic}`")
            for field, _ in fields:
                if field in ("未來學習規劃", "生涯發展方向", "與科系連結"):
                    value = inputs.get(field, "").strip()
                    for token in re.split(r"[、,。\s;；\n]+", value):
                        token = token.strip()
                        if 2 <= len(token) <= 12 and not token.isdigit():
                            tags.append(f"`{token}`")
            # 去重,保持最多 12 個
            seen: set[str] = set()
            uniq_tags: list[str] = []
            for t in tags:
                if t not in seen:
                    uniq_tags.append(t)
                    seen.add(t)
                if len(uniq_tags) >= 12:
                    break
            if uniq_tags:
                out.append(" ".join(uniq_tags))
            else:
                out.append("（未填寫）")
        elif body_lines:
            out.extend(body_lines)
        else:
            out.append("（未填寫）")
        out.append("")

    return "\n".join(out).rstrip() + "\n"


# 為了向後相容,保留舊版 build_summary 的引用別名(若有)
build_summary_legacy = None  # 已由上方 8 段版取代


def build_agent_prompt(
    topic: str,
    slide_format: str,
    fields: list[tuple[str, str]],
    inputs: dict[str, str],
    summary: str,
    *,
    style_id: str = "",
    custom_style_text: str = "",
    narrative_template: str = "",
    page_count: str = "",
    density: str = "",
    motion: str = "",
    reference_url: str = "",
) -> str:
    """組出會丟給 Agent 的完整 prompt,完全對齊 create-slide skill 的 8 步流程。

    設計原則:
    1. Agent 收到後,先讀 .agents/skills/create-slide/SKILL.md 與 slide-authoring/SKILL.md
    2. 依照 Step 2 的四題(美學/頁數/密度/動畫)套用已由 UI 收集的選項
    3. 套用學習歷程的敘事模板(三段式/STAR/5W1H/三層次)
    4. 最終產出符合 slide-authoring 規範的 slides/<id>/index.tsx
    5. 整份 prompt 也要可被 LLM 用來在 Streamlit 右側預覽區給出 Markdown 投影片草稿
    """
    # ── 收集欄位(包含附件路徑) ─────────────────────────────────────────────
    field_lines: list[str] = []
    for field, _ in fields:
        text_value = inputs.get(field, "").strip() or "（未填）"
        image_value = inputs.get(f"{field}__image", "").strip() or "（無附件）"
        field_lines.append(f"- {field}：{text_value}")
        field_lines.append(f"- {field}附件：{image_value}")

    # ── 美學方向:preset / 自訂 / 預設 ─────────────────────────────────────
    if custom_style_text.strip():
        style_block = (
            "**美學方向(Aesthetic)**: 使用者自訂\n"
            f"```\n{custom_style_text.strip()}\n```\n"
            "請把它視為對 palette / typography / motif 的明確指令,直接套用。"
        )
    elif style_id:
        preset = next((s for s in STYLE_PRESETS if s["id"] == style_id), None)
        if preset:
            style_block = (
                f"**美學方向(Aesthetic)**: {preset['label']}\n"
                f"- vibe: {preset['vibe']}\n"
                f"- 適合主題: {preset['best_for']}\n"
                f"- design hint: {preset['design_hint']}"
            )
            # ── 預建 theme bundle:6 個 ID 都對應 my-slide/themes/<id>.md ──
            if style_id in {
                "editorial-paper", "neon-night", "soft-pastel",
                "blueprint-doc", "academic-clean", "terminal-dev",
            }:
                style_block += (
                    "\n- **這是預建 theme bundle**。"
                    f"請先讀取 `my-slide/themes/{style_id}.md`,"
                    "它包含完整的 palette / typography / layout / fixed components"
                    "( Title / Footer / Eyebrow / Card 等) / motion keyframes / example usage,"
                    "把它的 fixed components 視為權威,直接照搬到 `index.tsx`,不要憑感覺改。"
                    "結尾請設定 `meta.theme = '" + style_id + "'`,以便 dev UI 的 Themes panel 對應。"
                )
        else:
            style_block = "**美學方向**: 由 Agent 自行從三個差異化方向中挑一個(對齊 create-slide Step 2 第 1 題)"
    else:
        style_block = "**美學方向**: 由 Agent 自行挑選(對齊 create-slide Step 2 第 1 題)"

    # ── 敘事模板 ───────────────────────────────────────────────────────────
    if narrative_template and narrative_template in NARRATIVE_TEMPLATES:
        tpl = NARRATIVE_TEMPLATES[narrative_template]
        tpl_lines = "\n".join(f"  {i + 1}. {step}" for i, step in enumerate(tpl["structure"]))
        narrative_block = (
            f"**敘事模板**: {narrative_template}(參考 STAR / 5W1H / 三段式 / 學習歷程三層次等常見格式)\n"
            f"- 適用主題: {', '.join(tpl['best_for'])}\n"
            f"- 頁面骨架建議:\n{tpl_lines}"
        )
    else:
        narrative_block = (
            "**敘事模板**: 由 Agent 依主題自動挑選(可參考 STAR / 5W1H / 三段式 / 學習歷程三層次等常見格式)"
        )

    # ── 頁數 / 密度 / 動畫(若沒填就交給 Agent 問或自訂) ───────────────
    page_count_line = f"**頁數**: {page_count}" if page_count else "**頁數**: 由 Agent 在 Step 2 中向使用者確認"
    density_line = f"**每頁文字密度**: {density}" if density else "**每頁文字密度**: 由 Agent 在 Step 2 中向使用者確認"
    motion_line = f"**動畫程度**: {motion}" if motion else "**動畫程度**: 由 Agent 在 Step 2 中向使用者確認"

    # ── 參考資料 ───────────────────────────────────────────────────────────
    ref_block = ""
    if reference_url.strip():
        ref_block = (
            f"\n**使用者提供的參考連結**: {reference_url.strip()}\n"
            "請先擷取該連結的視覺/結構重點,再融合進設計(若無法擷取也請在最終輸出中註明)。\n"
        )

    return (
        "============================================================\n"
        " 你是 open-slide 簡報助理,請嚴格依照 `create-slide` skill 的 8 步流程產出結果。\n"
        "============================================================\n\n"
        "## 0. 必讀 — 一開始先做這兩件事\n"
        "1. 讀取 `.agents/skills/create-slide/SKILL.md` 全文,理解 8 步流程(Step 1–8)。\n"
        "2. 讀取 `.agents/skills/slide-authoring/SKILL.md` 全文,理解 `slides/<id>/index.tsx` 的檔案契約、"
        "1920×1080 canvas、type scale、spacing、design system、image placeholder 等所有技術細節。\n\n"
        "## 1. Step 1 — 主題 / 投影片 ID\n"
        f"- 主題: **{topic}**\n"
        "- **deck-id 由使用者指定**: `learning-portfolio-{今天的日期}`,格式 `learning-portfolio-2026-06-03`。"
        "不要自己挑其他命名。所有產出檔案都必須放在 `my-slide/slides/<deck-id>/` 下。\n\n"
        "## 2. Step 2 — 已由 UI 收集的決策(請不要再重問)\n"
        f"- {style_block}\n"
        f"- {narrative_block}\n"
        f"- {page_count_line}\n"
        f"- {density_line}\n"
        f"- {motion_line}\n"
        "- Topic 與以上五個以外的細節,若仍有模糊,可在「給 Agent 的訊息」中以 1–2 個精簡問題反問使用者;否則請直接用合理預設往下做。\n\n"
        "## 3. Step 3–4 — 結構與視覺方向\n"
        f"- 套用上方「敘事模板」的骨架,並依「美學方向」決定 palette / typography / motif。\n"
        f"- 主題為「{topic}」,頁面以學習歷程審查者(教授 / 教授 + 招生委員)為目標讀者,"
        "每頁的目標是「讓審查者 30 秒內抓到重點」。\n"
        f"{ref_block}\n"
        "## 4. Step 5 — 設計系統\n"
        "- 務必在 `index.tsx` 開頭宣告 `export const design: DesignSystem = { … }`,"
        "並用 `var(--osd-*)` 引用,讓使用者能從 Design panel 動態調整。\n"
        "- 依 narrative_template 與 style preset 共同決定 palette / type scale / radius。\n\n"
        "## 5. Step 6 — 寫程式碼\n"
        "- 依 `slide-authoring` 規範完成 `slides/<id>/index.tsx`。\n"
        "- 單檔案,無 sibling `.tsx`/`.ts`/`README.md`,assets 放 `slides/<id>/assets/`。\n"
        "- 1920×1080 canvas,每頁 `width/height: 100%`,padding 120–160px。\n"
        "- hero 140–200px / section heading 80–120px / body 32–44px,密度=dense 時縮減到 28–32px。\n"
        "- 不要 import 任何 `react` 以外的套件;不要寫動畫 library 依賴。\n"
        "- **附件欄位**(欄位名以 `__image` 結尾)請「實嵌」到 slide,**不要**用 `<ImagePlaceholder>` 文字方塊:\n"
        "  - 先在 `my-slide/slides/<deck-id>/assets/` 建立資料夾\n"
        "  - 把每張附件下載下來,重新命名為安全檔名(僅英文/數字/底線),"
        "儲存為 `<safe-name>.png` / `<safe-name>.jpg`\n"
        "  - 在 `index.tsx` 開頭用 `import imgXxx from './assets/<safe-name>.png';` 引入\n"
        "  - 在 JSX 中用 `<img src={imgXxx} alt='...' />` 渲染\n\n"
        "## 6. Step 7 — 自評\n"
        "- 對照 slide-authoring 的 self-review checklist,逐項確認。\n"
        "- `meta.createdAt` 必須是 build-time 字串 — 寫程式前請先跑 `node -e \"console.log(new Date().toISOString())\"` "
        "取得當下 timestamp,再貼進檔案,不要自己寫死。\n\n"
        "## 7. Step 8 — 交付\n"
        "- 列出產出檔案路徑(嚴格遵守):`my-slide/slides/learning-portfolio-YYYY-MM-DD/index.tsx`。不要放在其他資料夾、不要換 deck-id。\n"
        "- 給出 1–2 句話的設計重點摘要。\n\n"
        "============================================================\n"
        " 使用者輸入資料\n"
        "============================================================\n"
        f"頁面: {PAGE_NAME}\n"
        f"簡報格式: {slide_format}\n"
        f"主題: {topic}\n\n"
        f"摘要:\n{summary}\n\n"
        "欄位資料:\n"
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


def render_result_card(
    placeholder,
    *,
    request_status: str,
    elapsed_seconds: int,
    presentation_path: str,
    presentation_file_uri: str,
    pdf_path: str,
    pdf_file_uri: str,
) -> None:
    """把『按鈕下方』的狀態卡渲染進 placeholder。

    共用於三個時機：fallback（render 開頭）、按鈕按下時、完成時。
    """
    if request_status == "requested":
        placeholder.info(
            f"⏳ 正在送交 Agent 產生簡報…（已等待約 {elapsed_seconds} 秒）"
            if elapsed_seconds
            else "⏳ 正在送交 Agent 產生簡報…"
        )
        return

    if request_status == "done" and presentation_path:
        placeholder.success("✅ 簡報已產生")
        placeholder.markdown(f"**檔案路徑**：`{presentation_path}`")
        if presentation_file_uri:
            placeholder.markdown(f"🔗 [本機檔案連結]({presentation_file_uri})")
        if pdf_path:
            pdf_file = Path(pdf_path)
            if pdf_file.exists():
                with pdf_file.open("rb") as handle:
                    placeholder.download_button(
                        "⬇️ 下載 PDF",
                        data=handle.read(),
                        file_name=pdf_file.name,
                        mime="application/pdf",
                        use_container_width=True,
                    )
                placeholder.markdown(f"**PDF 檔案網址**：`{pdf_file_uri}`")
        return

    if request_status == "error":
        placeholder.error("❌ 簡報產出失敗，請重試或檢查內容。")
        return

    # idle: 不顯示任何東西
    placeholder.empty()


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
    # ── 學習歷程 / 簡報風格決策(對應 create-slide Step 2) ──
    style_id = state.get("style_id", "")
    custom_style_text = state.get("custom_style_text", "")
    narrative_template = state.get("narrative_template", "")
    page_count_choice = state.get("page_count_choice", "")
    density_choice = state.get("density_choice", "")
    motion_choice = state.get("motion_choice", "")
    reference_url = state.get("reference_url", "")

    elapsed_seconds = 0
    if request_status == "requested" and request_started_at > 0:
        elapsed_seconds = max(0, int(time.time() - request_started_at))

    st.markdown("#### 學習歷程製作")
    render_open_slide_notice()

    # 宣告「按鈕下方」的動態狀態卡 placeholder；fallback 依當前 state 渲染。
    result_placeholder = st.empty()
    render_result_card(
        result_placeholder,
        request_status=request_status,
        elapsed_seconds=elapsed_seconds,
        presentation_path=presentation_path,
        presentation_file_uri=presentation_file_uri,
        pdf_path=pdf_path,
        pdf_file_uri=pdf_file_uri,
    )

    left_col, right_col = st.columns([1.45, 1], gap="large")

    with left_col:
        topic = st.selectbox("第一階段｜選擇主題", TOPIC_OPTIONS, index=TOPIC_OPTIONS.index(topic))
        st.caption(TOPIC_DESCRIPTIONS[topic])

        # ── Deck 輸出路徑預覽(讓使用者知道 slide 會放到哪) ─────────────
        from datetime import date
        _deck_id = f"learning-portfolio-{date.today().isoformat()}"
        _deck_target_path = f"my-slide/slides/{_deck_id}/"
        st.session_state["portfolio_deck_target_path"] = _deck_target_path
        st.session_state["portfolio_deck_id"] = _deck_id
        st.caption(f"🪪 **即將生成到** `{_deck_target_path}`(由 Agent 依 `create-slide` 寫入)")

        slide_format = st.radio(
            "簡報格式",
            options=list(SLIDE_FORMATS.keys()),
            index=list(SLIDE_FORMATS.keys()).index(slide_format),
            horizontal=True,
        )

        # ── 2×3 風格卡片網格(視覺化 preset 選擇) ────────────────────────
        st.markdown("#### 風格速覽 · 點選下方任一卡片可同步到上方選單")
        _render_style_card_grid()

        st.markdown("#### 第四階段｜選擇簡報風格(對應 create-slide Step 2)")
        st.caption(
            "提示:這裡的選項會直接餵給 Agent,Agent 會依它寫出對應的 `index.tsx`。"
            "若想完全自訂,選擇「自訂輸入」後填寫文字即可。"
        )

        # 美學方向(若 2×3 卡片被點選,先同步過來)
        if "portfolio_style_id" in st.session_state:
            pending = st.session_state["portfolio_style_id"]
            # 只在「自訂」以外的 preset ID 時,蓋過當前的 style_id(讓 selectbox 顯示對應 label)
            if pending in {p["id"] for p in STYLE_PRESETS}:
                style_id = pending
        style_options = [p["label"] for p in STYLE_PRESETS] + ["自訂輸入(下方填寫)"]
        current_style_label = next(
            (p["label"] for p in STYLE_PRESETS if p["id"] == style_id), "自訂輸入(下方填寫)"
        )
        chosen_style_label = st.selectbox(
            "美學方向(Aesthetic)",
            options=style_options,
            index=style_options.index(current_style_label) if current_style_label in style_options else 0,
            key="portfolio_style_selectbox",
        )
        if chosen_style_label == "自訂輸入(下方填寫)":
            style_id = "__custom__"
            custom_style_text = st.text_area(
                "自訂美學(描述 palette / 字體 / 視覺元素)",
                value=custom_style_text,
                placeholder="例:深藍漸層底 / 米白字 / 金色 accent,搭配中文襯線 display + 細引號 + 編輯式排版",
                height=80,
            )
        else:
            chosen = next(p for p in STYLE_PRESETS if p["label"] == chosen_style_label)
            style_id = chosen["id"]
            custom_style_text = ""
            st.session_state["portfolio_style_id"] = style_id  # 雙向同步
            st.caption(f"**vibe**: {chosen['vibe']}  \n**適合**: {chosen['best_for']}")

        # 敘事模板
        narrative_options = ["(由 Agent 自動挑選)"] + list(NARRATIVE_TEMPLATES.keys())
        if narrative_template not in narrative_options:
            narrative_template = narrative_options[0]
        narrative_template = st.selectbox(
            "敘事模板(學習歷程常用格式)",
            options=narrative_options,
            index=narrative_options.index(narrative_template),
            help="可選:三段式(背景→探究→反思)、STAR、5W1H、學習歷程三層次(知識/技能/態度)",
        )
        if narrative_template in NARRATIVE_TEMPLATES:
            st.caption(
                "建議頁面骨架:\n"
                + "\n".join(f"  {i + 1}. {s}" for i, s in enumerate(NARRATIVE_TEMPLATES[narrative_template]["structure"]))
            )

        # 頁數 / 密度 / 動畫
        col1, col2, col3 = st.columns(3)
        with col1:
            page_options = ["(由 Agent 決定)"] + PAGE_COUNT_PRESETS
            if page_count_choice not in page_options:
                page_count_choice = page_options[0]
            page_count_choice = st.selectbox("頁數", options=page_options, index=page_options.index(page_count_choice))
        with col2:
            density_options = ["(由 Agent 決定)"] + DENSITY_PRESETS
            if density_choice not in density_options:
                density_choice = density_options[0]
            density_choice = st.selectbox("每頁文字密度", options=density_options, index=density_options.index(density_choice))
        with col3:
            motion_options = ["(由 Agent 決定)"] + MOTION_PRESETS
            if motion_choice not in motion_options:
                motion_choice = motion_options[0]
            motion_choice = st.selectbox("動畫程度", options=motion_options, index=motion_options.index(motion_choice))

        reference_url = st.text_input(
            "參考連結(可貼一個你喜歡的學習歷程範例網址,Agent 會試著融合其視覺/結構)",
            value=reference_url,
            placeholder="https://...",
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
            agent_prompt = build_agent_prompt(
                topic,
                slide_format,
                fields,
                inputs,
                summary,
                style_id=style_id,
                custom_style_text=custom_style_text,
                narrative_template=narrative_template,
                page_count=page_count_choice,
                density=density_choice,
                motion=motion_choice,
                reference_url=reference_url,
            )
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
                    "style_id": style_id,
                    "custom_style_text": custom_style_text,
                    "narrative_template": narrative_template,
                    "page_count_choice": page_count_choice,
                    "density_choice": density_choice,
                    "motion_choice": motion_choice,
                    "reference_url": reference_url,
                }
            )
            save_page_data(PAGE_NAME, state, shell_root=SHELL_ROOT)
            # 立刻把狀態卡切到「處理中」
            render_result_card(
                result_placeholder,
                request_status="requested",
                elapsed_seconds=0,
                presentation_path="",
                presentation_file_uri="",
                pdf_path="",
                pdf_file_uri="",
            )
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
            # 完成時即時更新「按鈕下方」狀態卡
            render_result_card(
                result_placeholder,
                request_status="done",
                elapsed_seconds=0,
                presentation_path=presentation_path,
                presentation_file_uri=presentation_file_uri,
                pdf_path=pdf_path,
                pdf_file_uri=pdf_file_uri,
            )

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
                # PDF 下載按鈕已搬至「按鈕下方」狀態卡，這裡只保留檔案網址。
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
            "style_id": style_id,
            "custom_style_text": custom_style_text,
            "narrative_template": narrative_template,
            "page_count_choice": page_count_choice,
            "density_choice": density_choice,
            "motion_choice": motion_choice,
            "reference_url": reference_url,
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
