---
name: Editorial Paper
description: 暖白底 / 墨黑字 / 赭紅 accent 的紙本文藝排版,襯線 display + 編輯式留白
---

# Editorial Paper

暖白紙紋底,墨黑主字,赭紅色 accent,襯線 display 撐住大標,正文走人文 sans。版面留白寬鬆、細引號、章節頁碼。適合「課程學習成果」與「學系歷程自述」這類偏敘事、需要展現人文氣質的學習歷程。

## Palette

| Role        | Value     | Notes                                  |
| ----------- | --------- | -------------------------------------- |
| bg          | `#f6f1e8` | 暖白紙紋底                             |
| text        | `#1a1a1a` | 墨黑主字                               |
| accent      | `#b34a2f` | 赭紅 — 強調、章節標籤                   |
| muted       | `#7a6a55` | 棕灰 — 次要文字、頁碼                   |
| divider     | `#d8cfbe` | 細灰線 — 內文分區                       |
| card        | `#fbf7ee` | 內容卡淺一階                           |

## Typography

- Display font: `"Playfair Display", "Noto Serif TC", Georgia, serif` — weight 700–900,帶 0.02em letter-spacing 製造報章感。
- Body font: `"Noto Sans TC", system-ui, sans-serif` — weight 400,line-height 1.7。
- Type-scale overrides:
  - Hero title: 168 px(報章大標)
  - Section heading: 96 px
  - Page heading: 64 px
  - Body text: 36 px
  - Caption / label: 22 px(全部大寫,letter-spacing 0.22em)

## Layout

- Content padding: 160 px(報章式寬留白)
- Alignment: 左對齊,單欄主體
- Grid notes:章節之間留 96 px gap,內文每段不超過 5 行,引文 block 與正文左右縮進 64 px
- Footer:章節名(左)· 頁碼(右)

## Fixed components

這些是 paste-ready,直接複製到使用本 theme 的 `slides/<id>/index.tsx` 即可。

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"Playfair Display", "Noto Serif TC", Georgia, serif',
      fontSize: 168,
      fontWeight: 800,
      lineHeight: 1.05,
      letterSpacing: '-0.01em',
      margin: 0,
      color: '#1a1a1a',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = ({ section = 'CHAPTER' }: { section?: string }) => {
  const { current, total } = useSlidePageNumber();
  return (
    <div
      style={{
        position: 'absolute',
        left: 160,
        right: 160,
        bottom: 80,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        fontSize: 20,
        letterSpacing: '0.22em',
        textTransform: 'uppercase',
        color: '#7a6a55',
        borderTop: '1px solid #d8cfbe',
        paddingTop: 24,
      }}
    >
      <span>EDITORIAL · {section}</span>
      <span>{String(current).padStart(2, '0')} / {String(total).padStart(2, '0')}</span>
    </div>
  );
};
```

### Eyebrow / 章節標

```tsx
const Eyebrow = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontSize: 22,
      letterSpacing: '0.32em',
      textTransform: 'uppercase',
      color: '#b34a2f',
      marginBottom: 24,
    }}
  >
    — {children}
  </div>
);
```

### Pull-quote 引用塊

```tsx
const PullQuote = ({ children, attribution }: { children: React.ReactNode; attribution?: string }) => (
  <blockquote
    style={{
      margin: '64px 96px',
      padding: '0 0 0 32px',
      borderLeft: '3px solid #b34a2f',
      fontFamily: '"Playfair Display", "Noto Serif TC", Georgia, serif',
      fontStyle: 'italic',
      fontSize: 44,
      lineHeight: 1.4,
      color: '#1a1a1a',
    }}
  >
    <p style={{ margin: 0 }}>"{children}"</p>
    {attribution && (
      <footer style={{ marginTop: 24, fontStyle: 'normal', fontSize: 22, color: '#7a6a55', letterSpacing: '0.18em', textTransform: 'uppercase' }}>
        — {attribution}
      </footer>
    )}
  </blockquote>
);
```

## Motion

- Philosophy: **subtle** — 章節切換時 fade + 8 px Y-rise;引文首次入場時 fade 即可。
- Reusable keyframes:

```css
@keyframes ep-fade-up {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes ep-fade-in {
  from { opacity: 0; }
  to   { opacity: 1; }
}
.ep-fade-up { opacity: 0; animation: ep-fade-up 0.7s cubic-bezier(0.2, 0.7, 0.2, 1) forwards; }
.ep-fade-in { opacity: 0; animation: ep-fade-in 1.0s ease forwards; }
```

## Aesthetic

像翻開《人間福報》或《國家地理》雜誌的專題報導:暖白底帶紙紋、報章大標壓住視覺、章節之間的留白比內容更響亮。**不**做陰影、**不**用漸層、**不**用 emoji。色彩只用「墨黑 × 赭紅 × 暖白」三色,字體只用襯線 display + 同一套中文 sans。最適合主題:課程學習成果、學系歷程自述、探究式專題。

## Example usage

```tsx
const Cover: Page = () => (
  <div
    style={{
      width: '100%',
      height: '100%',
      background: '#f6f1e8',
      color: '#1a1a1a',
      padding: '160px 160px 0',
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'center',
      position: 'relative',
    }}
  >
    <Eyebrow>Chapter 01 · 課程學習成果</Eyebrow>
    <Title>以《紅樓夢》<br />讀家族企業的權力位移</Title>
    <p style={{ fontSize: 32, color: '#7a6a55', maxWidth: 1100, marginTop: 48, lineHeight: 1.7 }}>
      一份從文本分析延伸至現代管理學的探究報告。
    </p>
    <Footer section="COURSE · 文學與管理" />
  </div>
);
```
