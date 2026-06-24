---
name: Terminal Dev
description: 終端機風格的開發者簡報,深綠底 / 螢幕綠字 / 琥珀 prompt + 等寬字 + ASCII 框架
---

# Terminal Dev

深綠底、螢幕綠字、琥珀 prompt,純等寬字,ASCII 框架,類似 VS Code dark+ 或舊式 CRT 終端機。最適合「資訊工程 · 駭客松 · Side project · 任何想用程式碼說話」的學習歷程。

## Palette

| Role        | Value     | Notes                       |
| ----------- | --------- | --------------------------- |
| bg          | `#0d1117` | 接近 GitHub dark             |
| text        | `#c9d1d9` | 螢幕主字                     |
| accent      | `#7ee787` | 螢幕綠(成功 / keyword)      |
| accent2     | `#ffa657` | 琥珀(prompt / 警告)         |
| accent3     | `#79c0ff` | 藍(變數 / 標籤)             |
| muted       | `#6e7681` | 灰次要                       |
| divider     | `#30363d` | 細暗線                       |
| card        | `#161b22` | 卡片暗一階                   |

## Typography

- Display font: `"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace` — weight 600–700
- Body font: 同一套 mono(整份簡報都走等寬,這是這個 theme 的靈魂)
- Type-scale overrides:
  - Hero title: 132 px(等寬,給終端機感)
  - Section heading: 72 px
  - Body text: 28 px
  - Prompt line: 26 px

## Layout

- Content padding: 120 px
- Alignment: 左對齊,每頁都有 ASCII 框架 `┌── ... ──┐`
- Grid notes:prompt 行 `$ ` 開頭,輸出行縮排
- Footer:左下「~/portfolio/$」 / 右下頁碼

## Fixed components

### Title

```tsx
const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
      fontSize: 132,
      fontWeight: 700,
      lineHeight: 1.1,
      letterSpacing: '-0.02em',
      margin: 0,
      color: '#c9d1d9',
    }}
  >
    {children}
  </h1>
);
```

### Footer

```tsx
import { useSlidePageNumber } from '@open-slide/core';

const Footer = () => {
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
        fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
        fontSize: 22,
        color: '#6e7681',
        borderTop: '1px solid #30363d',
        paddingTop: 24,
      }}
    >
      <span>~/portfolio $ <span style={{ color: '#7ee787' }}>ls slides/</span></span>
      <span style={{ color: '#ffa657' }}>[{current}/{total}]</span>
    </div>
  );
};
```

### Eyebrow / prompt 行

```tsx
const Prompt = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
      fontSize: 26,
      color: '#c9d1d9',
    }}
  >
    <span style={{ color: '#ffa657' }}>~/portfolio $ </span>
    <span style={{ color: '#7ee787' }}>{children}</span>
  </div>
);
```

### ASCII frame

```tsx
const AsciiFrame = ({ title, children }: { title: string; children: React.ReactNode }) => (
  <div
    style={{
      border: '1px solid #30363d',
      borderRadius: 8,
      background: '#161b22',
      overflow: 'hidden',
    }}
  >
    <div
      style={{
        background: '#0d1117',
        borderBottom: '1px solid #30363d',
        padding: '12px 24px',
        fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
        fontSize: 22,
        color: '#ffa657',
        letterSpacing: '0.05em',
      }}
    >
      ┌─ {title} ─────────────────────────────────┐
    </div>
    <div
      style={{
        padding: 32,
        fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
        fontSize: 26,
        lineHeight: 1.7,
        color: '#c9d1d9',
      }}
    >
      {children}
    </div>
  </div>
);
```

### Terminal log 行(給成果或日誌)

```tsx
type LogLevel = 'info' | 'ok' | 'warn' | 'err';
const LogLine = ({ level = 'info', text }: { level?: LogLevel; text: string }) => {
  const color = {
    info: '#79c0ff',
    ok: '#7ee787',
    warn: '#ffa657',
    err: '#ff7b72',
  }[level];
  const tag = {
    info: 'INFO ',
    ok: 'OK   ',
    warn: 'WARN ',
    err: 'ERR  ',
  }[level];
  return (
    <div
      style={{
        fontFamily: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
        fontSize: 24,
        color: '#c9d1d9',
        lineHeight: 1.6,
      }}
    >
      <span style={{ color }}>[{level === 'ok' ? ' OK ' : level === 'warn' ? 'WARN' : level === 'err' ? ' ERR' : 'INFO '}]</span>{' '}
      {text}
    </div>
  );
};
```

## Motion

- Philosophy: **subtle** — 終端機式打字效果(逐字 reveal)最適合,但每頁最多用一次
- Reusable keyframes:

```css
@keyframes td-fade {
  from { opacity: 0; }
  to   { opacity: 1; }
}
@keyframes td-blink {
  0%, 49%   { opacity: 1; }
  50%, 100% { opacity: 0; }
}
.td-fade { opacity: 0; animation: td-fade 0.5s ease forwards; }
.td-caret::after {
  content: '▋';
  display: inline-block;
  margin-left: 4px;
  animation: td-blink 1.05s steps(1) infinite;
}
```

## Aesthetic

像打開 tmux 內的 vim:深色、純 mono、綠色 prompt、琥珀警告、ASCII 框線。**不**做陰影、**不**用漸層、**不**用插畫,所有視覺元素都用字元組合。色彩只有「螢幕綠 × 琥珀 × 藍 × 灰」四色。適合主題:資訊工程、駭客松、Side project、開源貢獻、任何想被工程教授認定「這個人會用 terminal」的內容。

## Example usage

```tsx
const Cover: Page = () => (
  <div style={{ width: '100%', height: '100%', background: '#0d1117', color: '#c9d1d9', padding: 120, position: 'relative' }}>
    <Prompt>cat ./about-me.txt</Prompt>
    <div style={{ height: 32 }} />
    <Title>$ whoami<br /><span style={{ color: '#7ee787' }}>→ 一個在終端機裡長大的高中生</span></Title>
    <p style={{ fontSize: 28, color: '#6e7681', maxWidth: 1100, marginTop: 48, lineHeight: 1.7 }}>
      從高一第一個 bash script,到高三自己寫的 CI/CD pipeline ——
      這份簡報是我對「為什麼我想讀資工」的逐行回應。
    </p>
    <Footer />
  </div>
);
```
