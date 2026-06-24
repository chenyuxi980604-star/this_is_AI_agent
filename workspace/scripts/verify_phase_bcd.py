with open(r'c:\Users\AI_1\Desktop\this_is_AI_agent\studio_shell\pages\3_學習歷程製作.py', 'r', encoding='utf-8') as f:
    s = f.read()

checks = {
    'STYLE_PRESETS 6 個': s.count('editorial-paper') + s.count('neon-night') + s.count('soft-pastel') + s.count('blueprint-doc') + s.count('academic-clean') + s.count('terminal-dev'),
    'SUMMARY_HEADINGS 8 段': s.count('SUMMARY_HEADINGS'),
    '_render_style_card_grid helper': s.count('_render_style_card_grid'),
    'themes/ 路徑注入': s.count('themes/'),
    'portfolio_deck_target_path': s.count('portfolio_deck_target_path'),
    '實嵌附件指示': s.count('不要**用 `<ImagePlaceholder>`'),
    '固定 deck-id': s.count('learning-portfolio-YYYY-MM-DD'),
    'deck 標題 cap': s.count('即將生成到'),
    '選用採用此風格': s.count('採用此風格'),
}
for k, v in checks.items():
    print(f'  {k}: {v}')
