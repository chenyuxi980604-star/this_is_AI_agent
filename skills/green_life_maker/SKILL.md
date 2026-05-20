# Skill: 綠生活心得製作 (Green Life Report Automator)

## 📋 技能描述
這是一個全自動化的專題出版引擎。透過引導式問答，收集使用者的綠生活實踐經驗（文字與影像），並自動進行內容強化、排版、品質控管（字數與檔案大小），最後生成一份專業、符合規格的 PDF 專題報告。

## 🚀 核心流程 (The 7-Phase Pipeline)

### Phase 1: 基本資料建立 (Identity Setup)
- **任務**：收集班級、座號、姓名、攤位主題、個人分組分工。
- **輸出**：建立專案 Metadata。

### Phase 2: 行動描述強化 (Action Documentation)
- **任務**：引導使用者描述具體行動。
- **規則**：檢查描述是否具體。禁止使用「我做了很多事」等籠統詞彙，必須包含「做了什麼、如何做」。

### Phase 3: 反思素材挖掘 (Reflective Thinking)
- **任務**：引導使用者進行深度反思。
- **規則**：必須包含「遇到的困難」與「對應的解決方法」。

### Phase 4: 能力成長追蹤 (Competency Tracking)
- **任務**：連結行動與能力成長。
- **規則**：確認成長的能力與 Phase 2/3 的經驗具備邏輯關聯性。

### Phase 5: 影像圖說整理 (Visual Documentation)
- **任務**：讀取指定資料夾內的圖片，並逐一詢問每張圖片的圖說（Caption）。
- **規則**：建立「圖片路徑 $\leftrightarrow$ 圖說文字」的對應關係。

### Phase 6: PDF 自動排版 (Automated Publishing)
- **任務**：使用 Python (ReportLab/FPDF) 生成 PDF。
- **排版規範**：
    - 封面：標題、個人資訊、日期。
    - 內頁：依序排列文字章節（行動、反思、成長）。
    - 影像頁：圖片展示 $\rightarrow$ 緊接圖說。

### Phase 7: 品質控管與優化 (QA & Optimization Loop)
- **檢查點 A (字數門檻)**：
    - 邏輯：計算 Phase 2-4 文字總量。
    - 規則：若 $< 100$ 字，發出警告並要求使用者補充。
- **檢查點 B (檔案大小門檻)**：
    - 邏輯：檢查 PDF 檔案大小是否 $< 4\text{MB}$。
    - **優化迴圈 (Optimization Loop)**：
        1. 若 $> 4\text{MB}$，啟動 `Image Compression`。
        2. 使用 `Pillow` 降低圖片 JPEG 品質 (Quality 75 $\rightarrow$ 50) 並縮小解析度。
        3. 重新執行 Phase 6 重新生成 PDF。
        4. 循環直到符合規格或達到最大壓縮次數。

## 🛠️ 技術規格 (Technical Stack)
- **語言**：Python 3.x
- **關鍵函式庫**：
    - `ReportLab` 或 `FPDF` (PDF 生成)
    - `Pillow` (影像處理與壓縮)
    - `pandas` (結構化資料儲存)
    - `os`, `pathlib` (檔案系統管理)
- **環境要求**：Windows (PowerShell 相容)

## ⚠️ 邊界案例處理 (Edge Cases)
- **圖片缺失**：若資料夾內無圖片，跳過 Phase 5，僅生成純文字報告。
- **壓縮極限**：若多次壓縮後仍 $> 4\text{MB}$，停止壓縮並通知使用者「請減少照片張數」。
- **字數不足**：若使用者拒絕補充字數，則依現有內容生成，但需在 PDF 頁首標註「內容完整度低」。
