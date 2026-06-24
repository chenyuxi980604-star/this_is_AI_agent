# Themes

6 個預建的 slide theme bundle。每個 theme 包含兩份檔案:

- `<id>.md` — agent-facing documentation(palette / typography / layout / fixed components / motion / aesthetic)
- `<id>.demo.tsx` — 預覽用 mini-slide,只出現在 dev UI 的 **Themes** panel,**不會**出現在 slide 列表

`create-slide` skill 會自動列出這 6 個 theme,並在選用時把 markdown 內的 palette / typography / fixed components 複製到實際 slide 的 `index.tsx`。

## 主題索引

| id | 名稱 | vibe | 適合主題 | 風格關鍵字 |
| --- | --- | --- | --- | --- |
| `editorial-paper` | 紙本文藝 | 暖白底 / 墨黑字 / 赭紅 accent + Playfair Display 襯線 | 課程學習成果 · 學系歷程自述 · 偏人文/敘事型 | 報章、襯線、留白、章節頁碼 |
| `neon-night` | 深色夜景 | 近黑底 / 米白字 / 琥珀霓虹 + Inter 大尺寸 display | 多元表現 · 競賽 · 營隊 · 想展現熱血/現代感 | 漸層光暈、dotted grid、霓虹、mono 標籤 |
| `soft-pastel` | 暖陽配色 | 米黃 / 焦糖棕 / 鼠尾草綠 + 圓潤 sans | 服務學習 · 社團 · 想營造溫暖親和 | 圓角卡、手繪風 blob、蜜桃橘 |
| `blueprint-doc` | 藍圖文件 | 淺藍格底 / 鋼藍字 / 琥珀 accent + 等寬標題 | 程式/實作類課程 · 工程相關科系申請 | 藍圖格線、規格標註、code block |
| `academic-clean` | 學術簡約 | 純白底 / 深灰字 / 校徽藍 accent + 襯線 display | 學系歷程自述 · 綜整心得 · 想走正式/穩重路線 | citation-style footer、編輯式排版、靜態 |
| `terminal-dev` | 終端機 | 深綠底 / 螢幕綠字 / 琥珀 prompt + 純等寬 | 資訊工程 · 駭客松 · Side project · 想用程式碼說話 | ASCII 框線、prompt 風、log 行 |

## 怎麼擴充

新增 theme 走 `.agents/skills/create-theme/SKILL.md` 的流程:寫 `themes/<new-id>.md` + `themes/<new-id>.demo.tsx`,並遵守 `slide-authoring` 的 1920×1080 / type scale / padding 規範。`create-slide` skill 會在下一次執行時自動列出新 theme。

> 提醒:不要修改 `package.json` / `open-slide.config.ts` / 其他 slide;theme bundle 只在 `themes/` 內。
