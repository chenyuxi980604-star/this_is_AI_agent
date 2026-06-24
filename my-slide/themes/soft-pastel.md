---
name: Soft Pastel
description: 暖陽配色 / 圓潤字體 / 插畫手感的溫暖簡報,米黃 × 焦糖 × 鼠尾草綠
---

# Soft Pastel

米黃底、焦糖棕字、鼠尾草綠 accent,搭配 Quicksand / Noto Sans TC Rounded 圓潤字體,圓角卡片與手繪風 icon。最適合「服務學習 · 社團 · 任何想營造溫暖親和」的主題。

## Palette

| Role        | Value     | Notes                  |
| ----------- | --------- | ---------------------- |
| bg          | `#fbf3e4` | 米黃                    |
| text        | `#3a2a1f` | 焦糖棕                  |
| accent      | `#7a9e6a` | 鼠尾草綠                |
| accent2     | `#e8a87c` | 蜜桃橘(次要)            |
| muted       | `#9a8675` | 灰棕次要文字             |
| card        | `#fef9eb` | 卡片淺一階              |
| cardHi      | `#f5e9c8` | 卡片亮一階(hover 感)    |
| divider     | `#e3d4b0` | 細棕線                  |

## Typography

- Display font: `"Quicksand", "Noto Sans TC Rounded", system-ui, sans-serif` — weight 600–700
- Body font: `"Noto Sans TC", system-ui, sans-serif` — weight 400,line-height 1.7
- Type-scale overrides:
  - Hero title: 168 px(更圓潤,letter-spacing 收緊)
  - Section heading: 88 px
  - Body text: 32 px
  - Caption: 22 px

## Layout

- Content padding: 140 px(略寬鬆,讓圓角卡呼吸)
- Alignment: 左對齊為主,但大量使用 2 欄 / 3 欄 grid
- Grid notes:卡片圓角 20–24 px,間距 32–48 px,絕不出現銳角分隔線
- Footer:章節名(中)+ 頁碼(右)

## Fixed components

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"Quicksand", "Noto Sans TC Rounded", system-ui, sans-serif',
      fontSize: 168,
      fontWeight: 700,
      lineHeight: 1.08,
      letterSpacing: '-0.01em',
      margin: 0,
      color: '#3a2a1f',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = ({ label = 'CHAPTER' }: { label?: string }) => {
  const { current, total } = useSlidePageNumber();
  return (
    <div
      style={{
        position: 'absolute',
        left: 140,
        right: 140,
        bottom: 80,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        fontSize: 22,
        color: '#9a8675',
      }}
    >
      <span style={{
        background: '#f5e9c8',
        borderRadius: 999,
        padding: '8px 24px',
        fontWeight: 600,
      }}>
        {label}
      </span>
      <span>{current} / {total}</span>
    </div>
  );
};
```

### Eyebrow

```tsx
const Eyebrow = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 12,
      background: '#7a9e6a',
      color: '#fbf3e4',
      borderRadius: 999,
      padding: '8px 24px',
      fontSize: 22,
      fontWeight: 600,
    }}
  >
    <span style={{ width: 8, height: 8, background: '#fbf3e4', borderRadius: '50%' }} />
    {children}
  </div>
);
```

### Soft card

```tsx
const SoftCard = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      background: '#fef9eb',
      border: '1px solid #e3d4b0',
      borderRadius: 24,
      padding: '40px 32px',
    }}
  >
    {children}
  </div>
);
```

## Motion

- Philosophy: **subtle** — 卡片進場時 fade + 12 px Y-rise,間隔 80 ms 階梯式出現
- Reusable keyframes:

```css
@keyframes sp-rise {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}
.sp-rise { opacity: 0; animation: sp-rise 0.7s cubic-bezier(0.2, 0.7, 0.2, 1) forwards; }
.sp-rise-1 { animation-delay: 0.0s; }
.sp-rise-2 { animation-delay: 0.08s; }
.sp-rise-3 { animation-delay: 0.16s; }
```

## Aesthetic

像打開手作市集的小卡:圓潤字體、米黃紙感、蜜桃橘 + 鼠尾草綠的配色像日光穿過窗簾。**不**做陰影,卡片只用顏色分層;**不**用漸層,僅在 hero 加一顆柔和 radial blob。適合主題:服務學習、社團、營隊、志工、任何想營造「我很願意付出」的內容。

## Example usage

```tsx
const Cover: Page = () => (
  <div style={{ width: '100%', height: '100%', background: '#fbf3e4', color: '#3a2a1f', padding: 140, position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
    <Eyebrow>服務學習 · 偏鄉課輔</Eyebrow>
    <Title>陪伴,是<br />最漫長的<br />學習。</Title>
    <p style={{ fontSize: 32, color: '#9a8675', maxWidth: 1000, marginTop: 48, lineHeight: 1.7 }}>
      兩年、十六個週末、四十個孩子的作業本 —— 我才學會放下「教」的心。
    </p>
    <Footer label="CHAPTER · 服務學習" />
  </div>
);
```
