---
name: Blueprint Doc
description: 藍圖文件 / 技術手冊感的工程簡報,淺藍格底 / 鋼藍字 / 琥珀 accent + 等寬標題
---

# Blueprint Doc

淺藍格底、鋼藍主字、琥珀 accent,等寬標題,schematic 框架。最適合「程式/實作類課程學習成果 · 工程相關科系申請」。

## Palette

| Role        | Value     | Notes                  |
| ----------- | --------- | ---------------------- |
| bg          | `#eef3fa` | 淺藍格底                |
| text        | `#0f2a4a` | 鋼藍主字                |
| accent      | `#d97706` | 琥珀 accent             |
| accent2     | `#0369a1` | 中藍(規格 / 標註)       |
| muted       | `#5b6b80` | 灰藍次要                |
| card        | `#fbfdff` | 卡片白底                |
| grid        | `rgba(15,42,74,0.07)` | 藍圖格線                |
| divider     | `#cbd5e1` | 分隔線                  |

## Typography

- Display font: `"JetBrains Mono", "SF Mono", ui-monospace, monospace` — weight 700,給標題 / 規格
- Body font: `"Inter", "Noto Sans TC", system-ui, sans-serif` — weight 400
- Type-scale overrides:
  - Hero title: 144 px(等寬,給工程感)
  - Section heading: 80 px
  - Body text: 32 px
  - Mono label: 20 px(letter-spacing 0.1em)

## Layout

- Content padding: 120 px
- Alignment: 左對齊,左上角永遠有「規格標籤」藍圖
- Grid notes:每頁都有藍圖格底(grid 32px);規格標註在右下或左下
- Footer:左上「SPEC·<id>」 / 右下頁碼

## Fixed components

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
      fontSize: 144,
      fontWeight: 700,
      lineHeight: 1.05,
      letterSpacing: '-0.02em',
      margin: 0,
      color: '#0f2a4a',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = ({ spec = 'SPEC-001' }: { spec?: string }) => {
  const { current, total } = useSlidePageNumber();
  return (
    <div
      style={{
        position: 'absolute',
        left: 120,
        right: 120,
        bottom: 80,
        display: 'flex',
        justifyContent: 'space-between',
        fontFamily: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
        fontSize: 20,
        letterSpacing: '0.1em',
        color: '#5b6b80',
        borderTop: '1px solid #cbd5e1',
        paddingTop: 24,
      }}
    >
      <span>SPEC · {spec}</span>
      <span>{String(current).padStart(3, '0')} / {String(total).padStart(3, '0')}</span>
    </div>
  );
};
```

### Eyebrow / 規格標

```tsx
const SpecLabel = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      display: 'inline-block',
      fontFamily: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
      fontSize: 20,
      letterSpacing: '0.1em',
      color: '#0369a1',
      border: '1px solid #0369a1',
      borderRadius: 4,
      padding: '6px 12px',
    }}
  >
    {children}
  </div>
);
```

### Code block

```tsx
const CodeBlock = ({ children, language = 'py' }: { children: string; language?: string }) => (
  <div
    style={{
      background: '#fbfdff',
      border: '1px solid #cbd5e1',
      borderRadius: 8,
      padding: '32px',
      fontFamily: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
      fontSize: 22,
      lineHeight: 1.6,
      color: '#0f2a4a',
    }}
  >
    <div
      style={{
        fontSize: 16,
        color: '#5b6b80',
        marginBottom: 16,
        letterSpacing: '0.1em',
        textTransform: 'uppercase',
      }}
    >
      {language}
    </div>
    <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{children}</pre>
  </div>
);
```

### Blueprint grid 背景

```tsx
const BlueprintGrid = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage:
        'linear-gradient(rgba(15,42,74,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(15,42,74,0.07) 1px, transparent 1px)',
      backgroundSize: '32px 32px',
      pointerEvents: 'none',
    }}
  />
);
```

## Motion

- Philosophy: **subtle** — 規格標籤進場時 fade;code block 進場時 fade + 8 px slide-in from left
- Reusable keyframes:

```css
@keyframes bd-fade {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes bd-slide-in {
  from { opacity: 0; transform: translateX(-12px); }
  to   { opacity: 1; transform: translateX(0); }
}
.bd-fade { opacity: 0; animation: bd-fade 0.8s ease forwards; }
.bd-slide-in { opacity: 0; animation: bd-slide-in 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) forwards; }
```

## Aesthetic

像翻開 IEEE 期刊或某個開源函式庫的技術手冊:淺藍格底像繪圖紙,規格用等寬 monospace,程式碼區塊一定要有,數字要清楚。**不**用漸層、**不**用插畫、**不**用 emoji。色彩只有「鋼藍 × 琥珀 × 灰藍」三色。適合主題:程式設計、機器學習、APP 開發、IoT、任何想被教授認定「真的會寫 code」的內容。

## Example usage

```tsx
const Cover: Page = () => (
  <div style={{ width: '100%', height: '100%', background: '#eef3fa', color: '#0f2a4a', padding: 120, position: 'relative' }}>
    <BlueprintGrid />
    <SpecLabel>SPEC · ML-2026</SpecLabel>
    <Title>用隨機森林<br />預測 YouBike 站點缺車</Title>
    <p style={{ fontSize: 30, color: '#5b6b80', maxWidth: 1100, marginTop: 48, lineHeight: 1.6 }}>
      以台北市 30 天即時資料訓練,RMSE = 2.31 ——
      並把模型包成 CLI 工具,被系學會拿去排班。
    </p>
    <Footer spec="ML-2026" />
  </div>
);
```
