import type { Page } from '@open-slide/core';

// ─── Theme: Academic Clean (純白 / 深灰 / 校徽藍) ───────────────────────────
// 與 themes/academic-clean.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#ffffff',
  text: '#1f2937',
  accent: '#1e3a8a',
  accent2: '#b91c1c',
  muted: '#6b7280',
  divider: '#e5e7eb',
  card: '#f9fafb',
};

const font = {
  display: '"Noto Serif TC", "Source Han Serif TC", Georgia, serif',
  body: '"Noto Sans TC", system-ui, sans-serif',
};

const fill = {
  width: '100%',
  height: '100%',
  background: palette.bg,
  color: palette.text,
  fontFamily: font.body,
  letterSpacing: '0',
  overflow: 'hidden',
  position: 'relative' as const,
};

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.display,
      fontSize: 160,
      fontWeight: 700,
      lineHeight: 1.08,
      letterSpacing: '-0.005em',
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
      fontSize: 88,
      fontWeight: 700,
      lineHeight: 1.1,
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h2>
);

const SectionDivider = ({ label }: { label: string }) => (
  <div style={{ display: 'flex', alignItems: 'center', gap: 24, marginBottom: 32 }}>
    <div
      style={{
        fontFamily: font.display,
        fontSize: 24,
        fontWeight: 700,
        color: palette.accent,
        letterSpacing: '0.18em',
        textTransform: 'uppercase',
      }}
    >
      {label}
    </div>
    <div style={{ flex: 1, height: 1, background: palette.accent, opacity: 0.3 }} />
  </div>
);

const Footer = ({ citation = 'SELF-STUDY · 2026' }: { citation?: string }) => (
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
      color: palette.muted,
      borderTop: `1px solid ${palette.divider}`,
      paddingTop: 24,
      letterSpacing: '0.05em',
    }}
  >
    <span>{citation}</span>
    <span style={{ fontWeight: 600, color: palette.accent }}>01 / 02</span>
    <span style={{ textAlign: 'right' }}>PORTFOLIO</span>
  </div>
);

const Citation = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontSize: 20,
      color: palette.muted,
      borderLeft: `2px solid ${palette.accent}`,
      paddingLeft: 16,
      fontStyle: 'italic',
    }}
  >
    {children}
  </div>
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <div
      style={{
        ...fill,
        padding: 160,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <SectionDivider label="PERSONAL STATEMENT · 01" />
      <Title>
        從一台壞掉的光譜儀,
        <br />
        談我為什麼想讀物理。
      </Title>
      <p
        style={{
          fontSize: 30,
          color: palette.muted,
          maxWidth: 1100,
          marginTop: 48,
          lineHeight: 1.7,
        }}
      >
        高二那年我在學校儀器室,看到一台被棄置十年的光譜儀 ——
        我花了整個暑假把它修好,並開始對光與物質的好奇。
      </p>
    </div>
    <Footer citation="STUDENT · 2026" />
  </div>
);

// ─── Page 2 — Two-column statement ────────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <div
      style={{
        ...fill,
        padding: 160,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <SectionDivider label="STATEMENT · 02" />
      <SectionTitle>三件讓我相信的事。</SectionTitle>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 64,
          marginTop: 64,
        }}
      >
        <div>
          <p style={{ fontSize: 32, lineHeight: 1.7, margin: 0, color: palette.text }}>
            一、光本身就是訊息。修光譜儀的過程讓我理解:不是我在「觀察」光,而是光在告訴我它經過了什麼。
          </p>
          <div style={{ height: 32 }} />
          <Citation>高二暑假,儀器室</Citation>
        </div>
        <div>
          <p style={{ fontSize: 32, lineHeight: 1.7, margin: 0, color: palette.text }}>
            二、修一台儀器,比讀十本課本更能讓我成為科學家。我喜歡用雙手驗證理論的工程面。
          </p>
          <div style={{ height: 32 }} />
          <Citation>2026 自主學習計畫</Citation>
        </div>
      </div>
    </div>
    <Footer citation="STUDENT · 2026" />
  </div>
);

export default [Cover, Content];
