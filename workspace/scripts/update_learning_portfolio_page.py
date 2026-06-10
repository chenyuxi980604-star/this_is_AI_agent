from pathlib import Path

page_path = Path(r"C:\Users\AI_1\Desktop\this_is_AI_agent\studio_shell\pages\3_學習歷程製作.py")
text = page_path.read_text(encoding="utf-8")

text = text.replace(
    'from __future__ import annotations\n\nimport sys\nfrom pathlib import Path\n\nimport streamlit as st\n',
    'from __future__ import annotations\n\nimport re\nimport sys\nfrom pathlib import Path\n\nimport streamlit as st\n',
)

insert_after = 'SKILL_MAP = {\n    "生成簡報": "create-slide",\n    "建立簡報主題": "create-theme",\n    "分析目前投影片": "current-slide",\n    "規劃投影片內容": "slide-authoring",\n    "套用修改建議": "apply-comments",\n}\n\n\n'
helpers = '''def parse_skill_result_to_slides(skill_result: str) -> list[dict]:\n    if not skill_result.strip():\n        return []\n\n    slides: list[dict] = []\n    sections = re.split(r"\\n(?=## )", skill_result.strip())\n    for section in sections:\n        section = section.strip()\n        if not section.startswith("## "):\n            continue\n\n        lines = [line.rstrip() for line in section.splitlines() if line.strip()]\n        if not lines:\n            continue\n\n        title = re.sub(r"^##\\s*", "", lines[0]).strip()\n        body_lines: list[str] = []\n        bullets: list[str] = []\n\n        for line in lines[1:]:\n            cleaned = line.strip()\n            if cleaned.startswith("- "):\n                bullets.append(cleaned[2:].strip())\n            else:\n                body_lines.append(cleaned)\n\n        slides.append(\n            {\n                "title": title,\n                "body": "\\n".join(body_lines).strip(),\n                "bullets": bullets,\n            }\n        )\n\n    return slides\n\n\n'''
text = text.replace(insert_after, insert_after + helpers)

old_block = '''    skill_result = state.get("skill_result", "")\n    selected_skill = state.get("selected_skill", "")\n    request_status = state.get("request_status", "idle")\n    skill_request = state.get("skill_request")\n    agent_prompt = state.get("agent_prompt", "")\n    pending_chat_request = state.get("pending_chat_request")\n'''
new_block = '''    skill_result = state.get("skill_result", "")\n    selected_skill = state.get("selected_skill", "")\n    request_status = state.get("request_status", "idle")\n    skill_request = state.get("skill_request")\n    agent_prompt = state.get("agent_prompt", "")\n    pending_chat_request = state.get("pending_chat_request")\n    slides = state.get("slides", [])\n\n    if skill_result and not slides:\n        slides = parse_skill_result_to_slides(skill_result)\n'''
text = text.replace(old_block, new_block)

text = text.replace(
    '                pending_chat_request = None\n                st.session_state[BUTTON_STATE_KEY] = None\n',
    '                pending_chat_request = None\n                slides = []\n                st.session_state[BUTTON_STATE_KEY] = None\n',
)

text = text.replace(
    '                request_status = "requested"\n                skill_result = ""\n                pending_chat_request = {\n',
    '                request_status = "requested"\n                skill_result = ""\n                slides = []\n                pending_chat_request = {\n',
)

text = text.replace(
    '                    "skill_result": skill_result,\n                    "pending_chat_request": pending_chat_request,\n',
    '                    "skill_result": skill_result,\n                    "pending_chat_request": pending_chat_request,\n                    "slides": slides,\n',
    1,
)

text = text.replace(
    '            "skill_result": skill_result,\n            "pending_chat_request": pending_chat_request,\n',
    '            "skill_result": skill_result,\n            "pending_chat_request": pending_chat_request,\n            "slides": slides,\n',
    1,
)

marker = '    if selected_skill:\n'
render_block = '''    if skill_result and not slides:\n        slides = parse_skill_result_to_slides(skill_result)\n        save_page_data(\n            PAGE_NAME,\n            {\n                "nickname": nickname,\n                "theme": theme,\n                "target_school": target_school,\n                "experience": experience,\n                "reflection": reflection,\n                "selected_skill": selected_skill,\n                "request_status": request_status,\n                "skill_request": skill_request,\n                "agent_prompt": agent_prompt,\n                "skill_result": skill_result,\n                "pending_chat_request": pending_chat_request,\n                "slides": slides,\n            },\n            shell_root=SHELL_ROOT,\n        )\n\n    if slides:\n        st.divider()\n        st.markdown("#### 簡報內容")\n        st.caption("以下內容已根據生成結果拆成可直接編輯的投影片。")\n\n        edited_slides: list[dict] = []\n        for index, slide in enumerate(slides, start=1):\n            with st.expander(f"第 {index} 頁｜{slide.get('title') or '未命名投影片'}", expanded=True):\n                title_value = st.text_input(\n                    f"投影片標題 {index}",\n                    value=slide.get("title", ""),\n                    key=f"slide_title_{index}",\n                )\n                body_value = st.text_area(\n                    f"投影片內文 {index}",\n                    value=slide.get("body", ""),\n                    key=f"slide_body_{index}",\n                    height=100,\n                )\n                bullets_text = "\\n".join(slide.get("bullets", []))\n                bullets_value = st.text_area(\n                    f"投影片重點 {index}（每行一點）",\n                    value=bullets_text,\n                    key=f"slide_bullets_{index}",\n                    height=140,\n                )\n                edited_slides.append(\n                    {\n                        "title": title_value,\n                        "body": body_value,\n                        "bullets": [line.strip() for line in bullets_value.splitlines() if line.strip()],\n                    }\n                )\n\n        slides = edited_slides\n        save_page_data(\n            PAGE_NAME,\n            {\n                "nickname": nickname,\n                "theme": theme,\n                "target_school": target_school,\n                "experience": experience,\n                "reflection": reflection,\n                "selected_skill": selected_skill,\n                "request_status": request_status,\n                "skill_request": skill_request,\n                "agent_prompt": agent_prompt,\n                "skill_result": skill_result,\n                "pending_chat_request": pending_chat_request,\n                "slides": slides,\n            },\n            shell_root=SHELL_ROOT,\n        )\n\n'''
text = text.replace(marker, render_block + marker, 1)

page_path.write_text(text, encoding="utf-8")
print("updated")
