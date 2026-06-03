from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from studio_shell.page_shell import page_shell
from studio_shell.shell_ui import format_extra_context, inject_style

st.set_page_config(page_title="點餐系統", page_icon="🍱", layout="wide")
inject_style()

MAIN_PRICES = {
    "牛肉麵": 120,
    "雞腿飯": 110,
    "滷肉飯": 80,
    "咖哩飯": 100,
}

ADDON_PRICES = {
    "滷蛋": 15,
    "青菜": 30,
    "飲料": 25,
    "炸豆腐": 40,
}


def render_main() -> str:
    st.markdown("#### 點餐表單")
    customer_name = st.text_input("顧客姓名", placeholder="例如：小明")

    col1, col2 = st.columns(2)
    with col1:
        main_meal = st.selectbox("主餐", list(MAIN_PRICES.keys()))
        quantity = st.number_input("數量", min_value=1, max_value=20, value=1, step=1)
    with col2:
        addons = st.multiselect("加點項目", list(ADDON_PRICES.keys()))
        spice = st.radio("辣度", ["不辣", "小辣", "中辣", "大辣"], horizontal=True)

    no_cilantro = st.checkbox("不要香菜")
    note = st.text_area("備註", placeholder="例如：飯少一點、湯分開裝")

    main_total = MAIN_PRICES[main_meal] * int(quantity)
    addon_total = sum(ADDON_PRICES[item] for item in addons) * int(quantity)
    total_price = main_total + addon_total

    st.divider()
    st.markdown("#### 訂單摘要")
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("主餐金額", f"${main_total}")
    col_b.metric("加點金額", f"${addon_total}")
    col_c.metric("總金額", f"${total_price}")

    summary = {
        "顧客姓名": customer_name or "（未填）",
        "主餐": main_meal,
        "數量": int(quantity),
        "加點": addons or ["無"],
        "辣度": spice,
        "不要香菜": "是" if no_cilantro else "否",
        "備註": note or "（無）",
        "總金額": total_price,
    }
    st.json(summary)

    if st.button("送出訂單", use_container_width=True):
        st.success("訂單已送出！")
        st.balloons()

    extra = format_extra_context(
        "點餐系統",
        顧客姓名=customer_name or "（未填）",
        主餐=main_meal,
        數量=int(quantity),
        加點=", ".join(addons) if addons else "無",
        辣度=spice,
        不要香菜="是" if no_cilantro else "否",
        備註=note or "（無）",
        總金額=total_price,
    )
    st.code(extra, language="text")
    return extra


page_shell(
    "點餐系統",
    "左邊填寫餐點與訂單內容，右邊 Agent 可根據你的訂單摘要回答。",
    render_main,
    page_name="點餐系統",
)
