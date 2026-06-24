from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "report"
ASSETS = REPORT / "assets"
OUT = ASSETS / "專題海報.png"

W, H = 1600, 2400
BG = "#fbf7ef"
INK = "#2f2a24"
MUTED = "#6f6256"
TERRACOTTA = "#b96b4f"
SAGE = "#7f9b86"
CREAM = "#fffdf8"
LINE = "#e3d6c7"
BLUE = "#4c6f86"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/msjhbd.ttc" if bold else "C:/Windows/Fonts/msjh.ttc",
        "C:/Windows/Fonts/NotoSansCJKtc-Bold.otf" if bold else "C:/Windows/Fonts/NotoSansCJKtc-Regular.otf",
        "C:/Windows/Fonts/mingliu.ttc",
    ]
    for p in candidates:
        try:
            if Path(p).exists():
                return ImageFont.truetype(p, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


F_TITLE = font(84, True)
F_SUB = font(30, False)
F_H = font(36, True)
F_BODY = font(25, False)
F_SMALL = font(20, False)
F_TINY = font(17, False)
F_CAP = font(22, True)


def rounded(draw: ImageDraw.ImageDraw, box, fill=CREAM, outline=LINE, width=2, radius=28):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def wrap_text(text: str, chars: int) -> list[str]:
    lines: list[str] = []
    for part in text.split("\n"):
        if not part:
            lines.append("")
        else:
            lines.extend(textwrap.wrap(part, width=chars, break_long_words=False, replace_whitespace=False))
    return lines


def draw_wrapped(draw: ImageDraw.ImageDraw, text: str, xy, max_chars: int, fill=INK, fnt=F_BODY, line_gap=8, bullet=False):
    x, y = xy
    prefix = "• " if bullet else ""
    for i, line in enumerate(wrap_text(text, max_chars)):
        draw.text((x, y), (prefix if i == 0 else "  ") + line, fill=fill, font=fnt)
        y += fnt.size + line_gap
    return y


def fit_image(path: Path, box, bg="#ffffff", border=True) -> Image.Image:
    x1, y1, x2, y2 = box
    bw, bh = x2 - x1, y2 - y1
    canvas = Image.new("RGB", (bw, bh), bg)
    img = Image.open(path).convert("RGB")
    img.thumbnail((bw - 28, bh - 28), Image.LANCZOS)
    canvas.paste(img, ((bw - img.width) // 2, (bh - img.height) // 2))
    if border:
        dd = ImageDraw.Draw(canvas)
        dd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=18, outline=LINE, width=2)
    return canvas


def section(draw: ImageDraw.ImageDraw, title: str, box, color=TERRACOTTA):
    rounded(draw, box)
    x1, y1, x2, _ = box
    draw.rounded_rectangle((x1, y1, x2, y1 + 58), radius=28, fill=color)
    draw.rectangle((x1, y1 + 28, x2, y1 + 58), fill=color)
    draw.text((x1 + 24, y1 + 12), title, fill="white", font=F_H)


def bullets(draw: ImageDraw.ImageDraw, items: Iterable[str], xy, max_chars: int, fnt=F_BODY, gap=10):
    x, y = xy
    for item in items:
        y = draw_wrapped(draw, item, (x, y), max_chars=max_chars, fnt=fnt, bullet=True)
        y += gap
    return y


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    poster = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(poster)

    # Header
    draw.rounded_rectangle((60, 46, W - 60, 250), radius=38, fill="#f0e1d4", outline="#d2b8a5", width=3)
    draw.text((95, 74), "學習歷程製作", fill=TERRACOTTA, font=F_TITLE)
    draw.text((101, 172), "高中生學習歷程簡報生成 App｜組別／組員：個人｜2026-06-24", fill=MUTED, font=F_SUB)
    draw.text((W - 470, 86), "主題 × 風格 × 敘事模板", fill=SAGE, font=F_H)

    # Intro
    section(draw, "1. 專題介紹", (60, 285, 1540, 515), SAGE)
    intro = [
        "協助高中生把零散學習經驗整理成可展示的學習歷程簡報。",
        "主要使用者：不熟悉格式、或不想花大量時間排版的高中生。",
        "核心目標：把『不會寫、不想花時間』轉成可依提示完成的流程。",
    ]
    bullets(draw, intro, (92, 365), max_chars=46, fnt=F_BODY)

    # Diagram row
    section(draw, "2. Server 環境", (60, 550, 770, 1035), BLUE)
    section(draw, "3. 系統概覽", (830, 550, 1540, 1035), TERRACOTTA)
    poster.paste(fit_image(ASSETS / "server-topology.png", (0, 0, 650, 380)), (90, 625))
    poster.paste(fit_image(ASSETS / "project-architecture.png", (0, 0, 650, 380)), (860, 625))

    # Three cards
    card_y1, card_y2 = 1070, 1545
    cols = [(60, 500), (580, 1020), (1100, 1540)]
    titles = ["4. 成果", "5. 創新／亮點", "6. 技術含量"]
    colors = [TERRACOTTA, SAGE, BLUE]
    content = [
        [
            "輸入主題、動機、過程與反思後，一鍵生成學習歷程簡報。",
            "圖片存到 public/uploads/；簡報 HTML 輸出到 public/presentations/。",
            "提問式引導分成背景／動機／過程／困難／成果／反思／延伸。",
        ],
        [
            "主題 × 視覺風格 × 敘事模板三軸交叉選配。",
            "依主題切換 STAR、5W1H、背景→探究→反思等敘事骨架。",
            "分頁式引導降低不知道從哪寫起的焦慮。",
        ],
        [
            "Streamlit 雙欄殼：左欄 UI + 右欄 Agent。",
            "my-slide（Vite + React）提供 6 種 theme preset。",
            "左欄狀態自動組裝成 prompt，交給右欄 AI 產出簡報。",
            "Mermaid CLI 產出個人架構圖。",
        ],
    ]
    for (x1, x2), title, color, items in zip(cols, titles, colors, content):
        section(draw, title, (x1, card_y1, x2, card_y2), color)
        bullets(draw, items, (x1 + 22, card_y1 + 78), max_chars=15, fnt=F_SMALL, gap=8)

    # Demo screenshots
    section(draw, "7. Demo 截圖", (60, 1580, 1540, 2245), TERRACOTTA)
    demo_boxes = [(95, 1680, 755, 2130), (845, 1680, 1505, 2130)]
    demo_titles = ["Demo 01 · 主介面：主題選擇 + 風格 swatch + 右欄 Agent", "Demo 02 · 提問式引導 + 生成簡報按鈕"]
    demo_paths = [ASSETS / "demo-01.png", ASSETS / "demo-02.png"]
    for box, title, path in zip(demo_boxes, demo_titles, demo_paths):
        x1, y1, x2, y2 = box
        rounded(draw, (x1 - 14, y1 - 52, x2 + 14, y2 + 52), fill="#fffaf3")
        draw.text((x1, y1 - 40), title, fill=INK, font=F_CAP)
        poster.paste(fit_image(path, (0, 0, x2 - x1, y2 - y1), bg="#ffffff"), (x1, y1))

    # Footer
    draw.rounded_rectangle((60, 2275, 1540, 2355), radius=26, fill="#efe3d6", outline="#d2b8a5", width=2)
    draw.text((90, 2296), "交件檔案：專題報告.md / 專題報告.pptx / 專題報告.docx / assets/專題海報.png", fill=MUTED, font=F_SMALL)
    draw.text((90, 2325), "安全提醒：報告與海報不顯示 api_key、Router 位址或個人敏感資訊。", fill=MUTED, font=F_TINY)

    poster.save(OUT, "PNG")
    print(f"OK: {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
