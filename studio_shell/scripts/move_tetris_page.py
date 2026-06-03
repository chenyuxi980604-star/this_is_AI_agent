from pathlib import Path

playground_path = Path('studio_shell/pages/2_Playground.py')
new_page_path = Path('studio_shell/pages/5_Tetris.py')

playground = playground_path.read_text(encoding='utf-8')

marker = 'def render_tetris() -> None:\n'
start = playground.index(marker)
page_shell_start = playground.index('\n\npage_shell(', start)
tetris_block = playground[start:page_shell_start]

new_page = f'''from __future__ import annotations

import html
import random
import sys
import time
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from studio_shell.page_shell import page_shell
from studio_shell.shell_ui import format_extra_context, inject_style

st.set_page_config(page_title="Tetris", page_icon="🧱", layout="wide")
inject_style()

BOARD_WIDTH = 10
BOARD_HEIGHT = 20
EMPTY = "."
AUTO_DROP_SECONDS = 0.65

PIECES = {{
    "I": {{
        "color": "#38bdf8",
        "cells": [(-1, 0), (0, 0), (1, 0), (2, 0)],
    }},
    "O": {{
        "color": "#facc15",
        "cells": [(0, 0), (1, 0), (0, 1), (1, 1)],
    }},
    "T": {{
        "color": "#c084fc",
        "cells": [(-1, 0), (0, 0), (1, 0), (0, 1)],
    }},
    "S": {{
        "color": "#4ade80",
        "cells": [(0, 0), (1, 0), (-1, 1), (0, 1)],
    }},
    "Z": {{
        "color": "#f87171",
        "cells": [(-1, 0), (0, 0), (0, 1), (1, 1)],
    }},
    "J": {{
        "color": "#60a5fa",
        "cells": [(-1, 0), (0, 0), (1, 0), (-1, 1)],
    }},
    "L": {{
        "color": "#fb923c",
        "cells": [(-1, 0), (0, 0), (1, 0), (1, 1)],
    }},
}}


def empty_board() -> list[list[str]]:
    return [[EMPTY for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]


def rotate_point(x: int, y: int, clockwise: bool) -> tuple[int, int]:
    return (y, -x) if clockwise else (-y, x)


def piece_cells(kind: str, rotation: int, x: int, y: int) -> list[tuple[int, int]]:
    cells = PIECES[kind]["cells"]
    rotated: list[tuple[int, int]] = []
    for px, py in cells:
        rx, ry = px, py
        for _ in range(rotation % 4):
            rx, ry = rotate_point(rx, ry, clockwise=True)
        rotated.append((x + rx, y + ry))
    return rotated


def is_valid_position(board: list[list[str]], kind: str, rotation: int, x: int, y: int) -> bool:
    for cx, cy in piece_cells(kind, rotation, x, y):
        if cx < 0 or cx >= BOARD_WIDTH or cy >= BOARD_HEIGHT:
            return False
        if cy >= 0 and board[cy][cx] != EMPTY:
            return False
    return True


def lock_piece(board: list[list[str]], kind: str, rotation: int, x: int, y: int) -> None:
    for cx, cy in piece_cells(kind, rotation, x, y):
        if 0 <= cy < BOARD_HEIGHT and 0 <= cx < BOARD_WIDTH:
            board[cy][cx] = kind


def clear_lines(board: list[list[str]]) -> int:
    kept_rows = [row for row in board if any(cell == EMPTY for cell in row)]
    cleared = BOARD_HEIGHT - len(kept_rows)
    while len(kept_rows) < BOARD_HEIGHT:
        kept_rows.insert(0, [EMPTY for _ in range(BOARD_WIDTH)])
    board[:] = kept_rows
    return cleared


def random_piece() -> str:
    return random.choice(list(PIECES.keys()))


def create_piece(kind: str) -> dict[str, int | str]:
    return {{"kind": kind, "rotation": 0, "x": BOARD_WIDTH // 2, "y": 0}}


def init_tetris_state() -> None:
    if "tetris_board" in st.session_state:
        return
    current = random_piece()
    nxt = random_piece()
    st.session_state.tetris_board = empty_board()
    st.session_state.tetris_current = create_piece(current)
    st.session_state.tetris_next = nxt
    st.session_state.tetris_score = 0
    st.session_state.tetris_lines = 0
    st.session_state.tetris_game_over = False
    st.session_state.tetris_last_drop = time.time()


def reset_tetris() -> None:
    keys = [
        "tetris_board",
        "tetris_current",
        "tetris_next",
        "tetris_score",
        "tetris_lines",
        "tetris_game_over",
        "tetris_last_drop",
    ]
    for key in keys:
        st.session_state.pop(key, None)
    init_tetris_state()


def spawn_next_piece() -> None:
    current_kind = str(st.session_state.tetris_next)
    st.session_state.tetris_current = create_piece(current_kind)
    st.session_state.tetris_next = random_piece()
    piece = st.session_state.tetris_current
    if not is_valid_position(
        st.session_state.tetris_board,
        str(piece["kind"]),
        int(piece["rotation"]),
        int(piece["x"]),
        int(piece["y"]),
    ):
        st.session_state.tetris_game_over = True


def hard_drop_y(board: list[list[str]], piece: dict[str, int | str]) -> int:
    x = int(piece["x"])
    y = int(piece["y"])
    rotation = int(piece["rotation"])
    kind = str(piece["kind"])
    while is_valid_position(board, kind, rotation, x, y + 1):
        y += 1
    return y


def move_piece(dx: int, dy: int) -> bool:
    if st.session_state.tetris_game_over:
        return False
    piece = st.session_state.tetris_current
    x = int(piece["x"]) + dx
    y = int(piece["y"]) + dy
    rotation = int(piece["rotation"])
    kind = str(piece["kind"])
    board = st.session_state.tetris_board
    if is_valid_position(board, kind, rotation, x, y):
        piece["x"] = x
        piece["y"] = y
        return True
    if dy == 1:
        lock_piece(board, kind, rotation, int(piece["x"]), int(piece["y"]))
        cleared = clear_lines(board)
        st.session_state.tetris_lines += cleared
        st.session_state.tetris_score += 10 + cleared * 100
        spawn_next_piece()
    return False


def rotate_piece(clockwise: bool) -> None:
    if st.session_state.tetris_game_over:
        return
    piece = st.session_state.tetris_current
    board = st.session_state.tetris_board
    new_rotation = (int(piece["rotation"]) + (1 if clockwise else -1)) % 4
    x = int(piece["x"])
    y = int(piece["y"])
    kind = str(piece["kind"])
    for kick_x in (0, -1, 1, -2, 2):
        if is_valid_position(board, kind, new_rotation, x + kick_x, y):
            piece["rotation"] = new_rotation
            piece["x"] = x + kick_x
            return


def do_hard_drop() -> None:
    if st.session_state.tetris_game_over:
        return
    piece = st.session_state.tetris_current
    board = st.session_state.tetris_board
    final_y = hard_drop_y(board, piece)
    piece["y"] = final_y
    lock_piece(board, str(piece["kind"]), int(piece["rotation"]), int(piece["x"]), int(piece["y"]))
    cleared = clear_lines(board)
    st.session_state.tetris_lines += cleared
    st.session_state.tetris_score += 30 + cleared * 100
    spawn_next_piece()


def maybe_auto_drop() -> None:
    if st.session_state.tetris_game_over:
        return
    now = time.time()
    if now - float(st.session_state.tetris_last_drop) >= AUTO_DROP_SECONDS:
        move_piece(0, 1)
        st.session_state.tetris_last_drop = now
        st.rerun()


def action_and_rerun(action: str) -> None:
    if action == "left":
        move_piece(-1, 0)
    elif action == "right":
        move_piece(1, 0)
    elif action == "down":
        move_piece(0, 1)
    elif action == "rotate_ccw":
        rotate_piece(clockwise=False)
    elif action == "rotate_cw":
        rotate_piece(clockwise=True)
    elif action == "drop":
        do_hard_drop()
    elif action == "reset":
        reset_tetris()
    else:
        return
    st.session_state.tetris_last_drop = time.time()
    st.rerun()


def board_html() -> str:
    board = st.session_state.tetris_board
    piece = st.session_state.tetris_current
    ghost_y = hard_drop_y(board, piece)
    active_cells = set(
        piece_cells(
            str(piece["kind"]),
            int(piece["rotation"]),
            int(piece["x"]),
            int(piece["y"]),
        )
    )
    ghost_cells = set(
        piece_cells(
            str(piece["kind"]),
            int(piece["rotation"]),
            int(piece["x"]),
            ghost_y,
        )
    )
    color = PIECES[str(piece["kind"])] ["color"]

    rows: list[str] = []
    for y in range(BOARD_HEIGHT):
        cells_html: list[str] = []
        for x in range(BOARD_WIDTH):
            classes = ["cell"]
            style = ""
            value = board[y][x]
            if value != EMPTY:
                classes.append("filled")
                style = f"background:{{PIECES[value]['color']}};"
            if (x, y) in ghost_cells and (x, y) not in active_cells and value == EMPTY:
                classes.append("ghost")
                style = f"background:{{color}};"
            if (x, y) in active_cells:
                classes.append("active")
                style = f"background:{{color}};"
            class_name = " ".join(classes)
            cells_html.append(f'<div class="{{class_name}}" style="{{style}}"></div>')
        rows.append(f'<div class="row">{{"".join(cells_html)}}</div>')
    return f'<div class="tetris-board">{{"".join(rows)}}</div>'


def next_piece_html(kind: str) -> str:
    cells = piece_cells(kind, 0, 1, 1)
    cell_set = set(cells)
    color = PIECES[kind]["color"]
    rows: list[str] = []
    for y in range(4):
        row_cells: list[str] = []
        for x in range(4):
            style = f"background:{{color}};" if (x, y) in cell_set else ""
            class_name = "next-cell filled" if (x, y) in cell_set else "next-cell"
            row_cells.append(f'<div class="{{class_name}}" style="{{style}}"></div>')
        rows.append(f'<div class="next-row">{{"".join(row_cells)}}</div>')
    return f'<div class="next-piece">{{"".join(rows)}}</div>'


{tetris_block.split('def render_tetris() -> None:\n',1)[1]}

def render_main() -> str:
    render_tetris()

    st.divider()
    st.markdown("#### 遊戲狀態")
    st.json(
        {{
            "俄羅斯方塊分數": st.session_state.get("tetris_score", 0),
            "消除行數": st.session_state.get("tetris_lines", 0),
            "遊戲狀態": "Game Over" if st.session_state.get("tetris_game_over", False) else "進行中",
            "下一個方塊": st.session_state.get("tetris_next", "（未產生）"),
        }}
    )

    st.markdown("#### 給 Agent 的摘要")
    extra = format_extra_context(
        "Tetris",
        俄羅斯方塊分數=st.session_state.get("tetris_score", 0),
        消除行數=st.session_state.get("tetris_lines", 0),
        遊戲狀態="Game Over" if st.session_state.get("tetris_game_over", False) else "進行中",
        下一個方塊=st.session_state.get("tetris_next", "（未產生）"),
    )
    st.code(extra, language="text")
    return extra


page_shell(
    "Tetris",
    "獨立頁面：把 Playground 的俄羅斯方塊移到這裡。",
    render_main,
    page_name="Tetris",
)
'''

updated_playground = playground
updated_playground = updated_playground.replace('import html\n', '')
updated_playground = updated_playground.replace('import random\n', '')
updated_playground = updated_playground.replace('import time\n', '')

start_render = updated_playground.index('def render_main() -> str:\n')
updated_playground = updated_playground[:start_render] + '''def render_main() -> str:
    st.markdown("#### 練習 1 · 心情儀表板")

    col1, col2 = st.columns(2)
    with col1:
        nickname = st.text_input("暱稱", key="playground_nickname", placeholder="例如：小明")
    with col2:
        mood = st.radio("今天心情", MOOD_OPTIONS, horizontal=True, key="playground_mood")

    energy = st.slider("能量", min_value=1, max_value=10, value=5, key="playground_energy")
    event = st.text_area(
        "今天發生一件事（一句話）",
        placeholder="例如：段考結束了",
        key="playground_event",
    )

    st.divider()
    st.markdown("#### 左欄狀態預覽")
    st.json(
        {
            "暱稱": nickname or "（未填）",
            "心情": mood,
            "能量": f"{energy}/10",
            "今日事件": event or "（未填）",
        }
    )

    st.markdown("#### 給 Agent 的摘要")
    extra = format_extra_context(
        "Playground",
        暱稱=nickname or "（未填）",
        心情=mood,
        能量=f"{energy}/10",
        今日事件=event or "（未填）",
    )
    st.code(extra, language="text")

    return extra
'''

playground_path.write_text(updated_playground, encoding='utf-8')
new_page_path.write_text(new_page, encoding='utf-8')
print('done')
