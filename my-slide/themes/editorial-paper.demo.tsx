import type { Page } from '@open-slide/core';

// ─── Theme: Editorial Paper (暖白紙紋 / 墨黑字 / 赭紅 accent) ──────────────────
// 與 themes/editorial-paper.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#f6f1e8',
  text: '#1a1a1a',
  accent: '#b34a2f',
  muted: '#7a6a55',
  divider: '#d8cfbe',
  card: '#fbf7ee',
};

const font = {
  display: '"Playfair Display", "Noto Serif TC", Georgia, serif',
  body: '"Noto Sans TC", system-ui, sans-serif',
};

const fill = {
  width: '100%',
  height: '100%',
  background: palette.bg,
  color: palette.text,
  fontFamily: font.body,
  letterSpacing: '0.005em',
  overflow: 'hidden',
  position: 'relative' as const,
};

// 細紙紋 — 用兩層 radial-gradient 模擬纖維,極淡
const PaperGrain = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage:
        'radial-gradient(rgba(122,106,85,0.05) 1px, transparent 1px), radial-gradient(rgba(179,74,47,0.025) 1px, transparent 1px)',
      backgroundSize: '4px 4px, 7px 7px',
      backgroundPosition: '0 0, 2px 3px',
      pointerEvents: 'none',
    }}
  />
);

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.display,
      fontSize: 168,
      fontWeight: 800,
      lineHeight: 1.05,
      letterSpacing: '-0.01em',
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h1>
);

const SectionTitle = ({ children }: { children: React.ReactNode }) => (
  <h2
    style={{
      fontFamily: font.display,
      fontSize: 96,
      fontWeight: 700,
      lineHeight: 1.1,
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h2>
);

const Eyebrow = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontSize: 22,
      letterSpacing: '0.32em',
      textTransform: 'uppercase',
      color: palette.accent,
      marginBottom: 24,
    }}
  >
    — {children}
  </div>
);

const Footer = ({ section = 'CHAPTER' }: { section?: string }) => {
  // Demo 不使用 useSlidePageNumber — 為了在 themes panel 內仍能預覽,用靜態常值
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
        color: palette.muted,
        borderTop: `1px solid ${palette.divider}`,
        paddingTop: 24,
      }}
    >
      <span>EDITORIAL · {section}</span>
      <span>01 / 03</span>
    </div>
  );
};

const PullQuote = ({ children, attribution }: { children: React.ReactNode; attribution?: string }) => (
  <blockquote
    style={{
      margin: '64px 96px',
      padding: '0 0 0 32px',
      borderLeft: `3px solid ${palette.accent}`,
      fontFamily: font.display,
      fontStyle: 'italic',
      fontSize: 44,
      lineHeight: 1.4,
      color: palette.text,
    }}
  >
    <p style={{ margin: 0 }}>“{children}”</p>
    {attribution && (
      <footer
        style={{
          marginTop: 24,
          fontStyle: 'normal',
          fontSize: 22,
          color: palette.muted,
          letterSpacing: '0.18em',
          textTransform: 'uppercase',
        }}
      >
        — {attribution}
      </footer>
    )}
  </blockquote>
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <PaperGrain />
    <div
      style={{
        ...fill,
        padding: '160px 160px 0',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Eyebrow>Chapter 01 · 課程學習成果</Eyebrow>
      <Title>
        以《紅樓夢》
        <br />
        讀家族企業的權力位移
      </Title>
      <p
        style={{
          fontSize: 32,
          color: palette.muted,
          maxWidth: 1100,
          marginTop: 48,
          lineHeight: 1.7,
        }}
      >
        一份從文本分析延伸至現代管理學的探究報告 ——
        比較賈府三家盛衰與台灣中小企業代際傳承的決策模式。
      </p>
    </div>
    <Footer section="COURSE · 文學與管理" />
  </div>
);

// ─── Page 2 — Content with pull-quote ─────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <PaperGrain />
    <div
      style={{
        ...fill,
        padding: '160px 160px 0',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'flex-start',
      }}
    >
      <Eyebrow>探究過程</Eyebrow>
      <SectionTitle>從文本到組織 —— 三層次的權力分析</SectionTitle>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 64,
          marginTop: 80,
        }}
      >
        <div>
          <div
            style={{
              fontSize: 22,
              letterSpacing: '0.22em',
              textTransform: 'uppercase',
              color: palette.accent,
              marginBottom: 16,
            }}
          >
            文本層
          </div>
          <p style={{ fontSize: 30, lineHeight: 1.7, margin: 0, color: palette.text }}>
            以情節段落編碼 217 條「權力事件」,標註發起者、對象與結果,
            並比對榮寧兩府的對應場景。
          </p>
        </div>
        <div>
          <div
            style={{
              fontSize: 22,
              letterSpacing: '0.22em',
              textTransform: 'uppercase',
              color: palette.accent,
              marginBottom: 16,
            }}
          >
            組織層
          </div>
          <p style={{ fontSize: 30, lineHeight: 1.7, margin: 0, color: palette.text }}>
            訪談三家中型企業第二代管理者,驗證「治理斷裂 → 家族裂解」的模式是否在當代重演。
          </p>
        </div>
      </div>

      <PullQuote attribution="研究者反思 · 2026.04">
        我原本以為紅學是文學問題,做下去才發現 —— 它是組織問題,也是我自己的家族問題。
      </PullQuote>
    </div>
    <Footer section="CHAPTER · 02" />
  </div>
);

// ─── Page 3 — Closer / data card ──────────────────────────────────────────────
const Closer: Page = () => (
  <div style={fill}>
    <PaperGrain />
    <div
      style={{
        ...fill,
        padding: '160px 160px 0',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Eyebrow>量化成果</Eyebrow>
      <SectionTitle>一份 24 頁的比較研究</SectionTitle>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: 48,
          marginTop: 80,
        }}
      >
        {[
          { num: '217', label: '權力事件編碼' },
          { num: '12', label: '深度訪談' },
          { num: '3', label: '企業個案' },
        ].map((stat) => (
          <div
            key={stat.label}
            style={{
              background: palette.card,
              border: `1px solid ${palette.divider}`,
              borderRadius: 4,
              padding: '48px 32px',
            }}
          >
            <div
              style={{
                fontFamily: font.display,
                fontSize: 96,
                fontWeight: 800,
                color: palette.accent,
                lineHeight: 1,
              }}
            >
              {stat.num}
            </div>
            <div
              style={{
                fontSize: 22,
                letterSpacing: '0.18em',
                textTransform: 'uppercase',
                color: palette.muted,
                marginTop: 16,
              }}
            >
              {stat.label}
            </div>
          </div>
        ))}
      </div>
    </div>
    <Footer section="END · 03" />
  </div>
);

export default [Cover, Content, Closer];
