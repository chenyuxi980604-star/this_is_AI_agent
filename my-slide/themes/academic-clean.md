---
name: Academic Clean
description: 純白底 / 深灰字 / 校徽藍 accent 的學術簡報,襯線 display + 編輯式排版,大學申請最穩
---

# Academic Clean

純白底、深灰字、校徽藍 accent,襯線 display,編輯設計式排版,清晰層級與 citation-style footer。最適合「學系歷程自述 · 綜整心得 · 想走正式/穩重路線」的學習歷程。

## Palette

| Role        | Value     | Notes                       |
| ----------- | --------- | --------------------------- |
| bg          | `#ffffff` | 純白                         |
| text        | `#1f2937` | 深灰主字                     |
| accent      | `#1e3a8a` | 校徽藍                       |
| accent2     | `#b91c1c` | 紅色(強調段落用)             |
| muted       | `#6b7280` | 灰次要                       |
| divider     | `#e5e7eb` | 細灰線                       |
| card        | `#f9fafb` | 內文區塊淺底                 |

## Typography

- Display font: `"Noto Serif TC", "Source Han Serif TC", Georgia, serif` — weight 700
- Body font: `"Noto Sans TC", system-ui, sans-serif` — weight 400,line-height 1.7
- Type-scale overrides:
  - Hero title: 160 px
  - Section heading: 88 px
  - Body text: 32 px
  - Caption: 22 px(letter-spacing 0.05em)

## Layout

- Content padding: 160 px(報章式寬留白)
- Alignment: 左對齊,但章節標題下常有 1px 細線分區
- Grid notes:內容區最大寬 1100 px,正文段落之間 32 px gap
- Footer:左 citation-style 標籤 + 中間頁碼 + 右日期

## Fixed components

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"Noto Serif TC", "Source Han Serif TC", Georgia, serif',
      fontSize: 160,
      fontWeight: 700,
      lineHeight: 1.08,
      letterSpacing: '-0.005em',
      margin: 0,
      color: '#1f2937',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = ({ citation = 'SELF-STUDY · 2026' }: { citation?: string }) => {
  const { current, total } = useSlidePageNumber();
  return (
    <div
      style={{
        position: 'absolute',
        left: 160,
        right: 160,
        bottom: 80,
        display: 'grid',
        gridTemplateColumns: '1fr auto 1fr',
        alignItems: 'center',
        fontSize: 20,
        color: '#6b7280',
        borderTop: '1px solid #e5e7eb',
        paddingTop: 24,
        letterSpacing: '0.05em',
      }}
    >
      <span>{citation}</span>
      <span style={{ fontWeight: 600, color: '#1e3a8a' }}>
        {String(current).padStart(2, '0')} / {String(total).padStart(2, '0')}
      </span>
      <span style={{ textAlign: 'right' }}>PORTFOLIO</span>
    </div>
  );
};
```

### Section divider

```tsx
const SectionDivider = ({ label }: { label: string }) => (
  <div
    style={{
      display: 'flex',
      alignItems: 'center',
      gap: 24,
      marginBottom: 32,
    }}
  >
    <div
      style={{
        fontFamily: '"Noto Serif TC", "Source Han Serif TC", Georgia, serif',
        fontSize: 24,
        fontWeight: 700,
        color: '#1e3a8a',
        letterSpacing: '0.18em',
        textTransform: 'uppercase',
      }}
    >
      {label}
    </div>
    <div style={{ flex: 1, height: 1, background: '#1e3a8a', opacity: 0.3 }} />
  </div>
);
```

### Citation / 引用條目

```tsx
const Citation = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontSize: 20,
      color: '#6b7280',
      borderLeft: '2px solid #1e3a8a',
      paddingLeft: 16,
      fontStyle: 'italic',
    }}
  >
    {children}
  </div>
);
```

## Motion

- Philosophy: **static** — 編輯設計感不適合動畫,所有元素即時進場
- 無 keyframes
- 若一定要動,僅允許 1 段 fade in:

```css
@keyframes ac-fade {
  from { opacity: 0; }
  to   { opacity: 1; }
}
.ac-fade { opacity: 0; animation: ac-fade 0.6s ease forwards; }
```

## Aesthetic

像翻開大學申請備審資料的精裝版:純白底、襯線大標、深灰正文、細灰線分區、citation-style 頁尾。**不**做陰影、**不**用漸層、**不**用插畫、**不**用 emoji。色彩只有「深灰 × 校徽藍 × 細灰線」三色。適合主題:學系歷程自述、綜整心得、想給審查委員看到「我準備好了」的內容。

## Example usage

```tsx
const Cover: Page = () => (
  <div style={{ width: '100%', height: '100%', background: '#ffffff', color: '#1f2937', padding: 160, position: 'relative' }}>
    <SectionDivider label="PERSONAL STATEMENT · 01" />
    <Title>從一台壞掉的光譜儀,<br />談我為什麼想讀物理。</Title>
    <p style={{ fontSize: 30, color: '#6b7280', maxWidth: 1100, marginTop: 48, lineHeight: 1.7 }}>
      高二那年我在學校儀器室,看到一台被棄置十年的光譜儀 ——
      我花了整個暑假把它修好,並開始對光與物質的好奇。
    </p>
    <Footer citation="STUDENT · 2026" />
  </div>
);
```
