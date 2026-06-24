import sys

path = r'c:\Users\AI_1\Desktop\this_is_AI_agent\studio_shell\pages\3_學習歷程製作.py'
with open(path, 'r', encoding='utf-8') as f:
    src = f.read()

old = '"- 列出產出檔案路徑(`slides/<id>/index.tsx`)。\\n"'
new = '"- 列出產出檔案路徑(嚴格遵守):`my-slide/slides/learning-portfolio-YYYY-MM-DD/index.tsx`。不要放在其他資料夾、不要換 deck-id。\\n"'

n = src.count(old)
print('count =', n)

src2 = src.replace(old, new, 1)
print('changed =', src2 != src)

with open(path, 'w', encoding='utf-8') as f:
    f.write(src2)
print('written')
