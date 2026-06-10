from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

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

PAGE_NAME = "MySlide"
DEFAULT_URL = "http://localhost:5173"
DEFAULT_PROJECT_PATH = str(PROJECT_ROOT / "my-slide")

st.set_page_config(page_title="My Slide", page_icon="🖼️", layout="wide")
inject_style()


def render_main() -> str:
    state = load_page_data(PAGE_NAME, shell_root=SHELL_ROOT)

    st.markdown("#### my-slide 簡報工作台")
    st.caption("在這一頁直接嵌入 my-slide 開發畫面；先在本機啟動 my-slide dev server，再回到這頁使用。")

    project_path = st.text_input(
        "my-slide 專案路徑",
        value=state.get("project_path", DEFAULT_PROJECT_PATH),
        placeholder=DEFAULT_PROJECT_PATH,
    )
    dev_server_url = st.text_input(
        "my-slide 網址",
        value=state.get("dev_server_url", DEFAULT_URL),
        placeholder=DEFAULT_URL,
    )
    slide_id = st.text_input(
        "預設 slide id",
        value=state.get("slide_id", "getting-started"),
        placeholder="例如：getting-started 或 my-slide",
    )
    auto_embed = st.checkbox(
        "自動嵌入 my-slide",
        value=bool(state.get("auto_embed", True)),
    )
    iframe_height = st.slider(
        "嵌入高度",
        min_value=480,
        max_value=1200,
        value=int(state.get("iframe_height", 720)),
        step=40,
    )

    save_page_data(
        PAGE_NAME,
        {
            "project_path": project_path,
            "dev_server_url": dev_server_url,
            "slide_id": slide_id,
            "auto_embed": auto_embed,
            "iframe_height": iframe_height,
        },
        shell_root=SHELL_ROOT,
    )

    st.divider()
    st.markdown("#### 使用方式")
    st.code(f"cd {project_path}\npnpm install\npnpm dev", language="bash")
    st.markdown(
        """
1. 先在 `my-slide` 目錄啟動開發伺服器。
2. 預設網址通常是 `http://localhost:5173`。
3. 啟動後，下面會直接在這頁嵌入 my-slide 畫面。
4. 你也可以請右欄 Agent 幫你修改 `my-slide/slides/...` 裡的簡報內容。
"""
    )

    if slide_id:
        st.markdown(f"目前預設 slide：`{slide_id}`")

    st.divider()
    st.markdown("#### my-slide 預覽")
    if auto_embed and dev_server_url.strip():
        components.iframe(dev_server_url.strip(), height=iframe_height, scrolling=True)
    else:
        st.info("已關閉自動嵌入。你仍可用上方網址與路徑設定 my-slide。")

    st.divider()
    st.markdown("#### 給 Agent 的摘要")
    extra = format_extra_context(
        PAGE_NAME,
        共享資料檔=str(shared_data_path(PAGE_NAME, shell_root=SHELL_ROOT)),
        my_slide專案路徑=project_path or "（未填）",
        my_slide網址=dev_server_url or "（未填）",
        預設slide_id=slide_id or "（未填）",
        自動嵌入="是" if auto_embed else "否",
        嵌入高度=iframe_height,
    )
    st.code(extra, language="text")
    return extra


page_shell(
    "My Slide",
    "在左欄直接嵌入 my-slide，方便製作與預覽 Agents 簡報。",
    render_main,
    page_name=PAGE_NAME,
)
