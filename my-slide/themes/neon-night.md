---
name: Neon Night
description: 深色底 / 米白字 / 琥珀霓虹 accent 的夜景簡報,大尺寸 display sans + 漸層光暈
---

# Neon Night

近黑底配米白字,琥珀或青藍霓虹當 accent,dotted grid 背景、radial halo、玻璃卡。最適合「多元表現 · 競賽 · 營隊 · 任何想展現熱血/現代感」的學習歷程。

## Palette

| Role        | Value     | Notes                          |
| ----------- | --------- | ------------------------------ |
| bg          | `#0c0c14` | 接近黑                          |
| text        | `#f4ecdc` | 米白                            |
| accent      | `#ff6b35` | 琥珀霓虹                        |
| accent2     | `#5fe0c0` | 青藍霓虹(次要 accent)          |
| muted       | `#7a7367` | 灰棕次要文字                    |
| dim         | `#3a3733` | 分隔線 / 暗色背景層次            |
| surface     | `#15151f` | 卡片底                          |
| surfaceHi   | `#1d1d2a` | 卡片亮一階                      |

## Typography

- Display font: `"Inter", "SF Pro Display", system-ui, sans-serif` — weight 800–900
- Body font: `"Inter", "SF Pro Text", system-ui, sans-serif` — weight 400–500
- Mono: `"JetBrains Mono", "SF Mono", ui-monospace, monospace` — 給數據 / eyebrow / 規格用
- Type-scale overrides:
  - Hero title: 184 px
  - Section heading: 96 px
  - Body text: 32 px
  - Mono caption: 22 px(letter-spacing 0.22em,全大寫)

## Layout

- Content padding: 120 px
- Alignment: 居中或左對齊皆可,但 hero 區要有 radial halo 平衡
- Grid notes:左半資訊 + 右半數據大字的 split layout 最常見
- Footer:章節編號(左)· 頁碼(右),mono 字體

## Fixed components

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"Inter", "SF Pro Display", system-ui, sans-serif',
      fontSize: 184,
      fontWeight: 900,
      lineHeight: 0.96,
      letterSpacing: '-0.04em',
      margin: 0,
      color: '#f4ecdc',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = ({ code = 'NEON · 01' }: { code?: string }) => {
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
        fontSize: 22,
        letterSpacing: '0.22em',
        textTransform: 'uppercase',
        color: '#7a7367',
      }}
    >
      <span>{code}</span>
      <span>{String(current).padStart(2, '0')} / {String(total).padStart(2, '0')}</span>
    </div>
  );
};
```

### Eyebrow

```tsx
const Eyebrow = ({ children, color }: { children: React.ReactNode; color?: string }) => (
  <div
    style={{
      fontFamily: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
      fontSize: 22,
      letterSpacing: '0.24em',
      textTransform: 'uppercase',
      color: color ?? '#ff6b35',
    }}
  >
    {children}
  </div>
);
```

### Radial halo 背景

```tsx
const Halo = () => (
  <div
    style={{
      position: 'absolute',
      right: -200,
      top: '50%',
      width: 1100,
      height: 1100,
      transform: 'translateY(-50%)',
      borderRadius: '50%',
      background: 'radial-gradient(circle, rgba(255,107,53,0.22) 0%, rgba(255,107,53,0) 60%)',
      pointerEvents: 'none',
    }}
  />
);
```

### Dotted grid 背景

```tsx
const DottedGrid = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage: 'radial-gradient(rgba(255,107,53,0.10) 1px, transparent 1px)',
      backgroundSize: '32px 32px',
      maskImage: 'radial-gradient(ellipse at 70% 30%, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)',
      WebkitMaskImage: 'radial-gradient(ellipse at 70% 30%, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)',
      pointerEvents: 'none',
    }}
  />
);
```

## Motion

- Philosophy: **subtle** — 標題進場時 fade + 18 px Y-rise;卡片進場時 fade + 12 px scale(1 → 1.02 過渡)
- Reusable keyframes:

```css
@keyframes nn-fade-up {
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes nn-fade-in {
  from { opacity: 0; }
  to   { opacity: 1; }
}
.nn-fade-up { opacity: 0; animation: nn-fade-up 0.9s cubic-bezier(0.2, 0.7, 0.2, 1) forwards; }
.nn-fade-in { opacity: 0; animation: nn-fade-in 1.2s ease forwards; }
```

## Aesthetic

夜色城市 / 霓虹招牌 / 全螢幕 LED 牆。不做擬物、不做插畫,只用大色塊 + 霓虹光暈 + mono 標籤。**允許**漸層(僅 radial halo 與霓虹光暈),**不**用陰影,卡片用 1px border + 半透明底。適合主題:多元表現(競賽、營隊、學生會、創業)、任何想展現「我在燃燒」的內容。

## Example usage

```tsx
const Cover: Page = () => (
  <div style={{ width: '100%', height: '100%', background: '#0c0c14', color: '#f4ecdc', padding: 120, position: 'relative', display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
    <DottedGrid />
    <Halo />
    <Eyebrow>// SIDE PROJECT · 2026</Eyebrow>
    <Title>把黑客松<br />搬進醫院</Title>
    <p style={{ fontSize: 32, color: '#7a7367', maxWidth: 1100, marginTop: 32, lineHeight: 1.6 }}>
      48 小時內和 12 位工程師為護理師打造一套交班系統 ——
      從使用者訪談到現場 demo。
    </p>
    <Footer code="MED·HACK · COVER" />
  </div>
);
```
