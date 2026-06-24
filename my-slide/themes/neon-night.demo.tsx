import type { Page } from '@open-slide/core';

// ─── Theme: Neon Night (深色底 / 米白字 / 琥珀霓虹) ──────────────────────────
// 與 themes/neon-night.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#0c0c14',
  text: '#f4ecdc',
  accent: '#ff6b35',
  accent2: '#5fe0c0',
  muted: '#7a7367',
  dim: '#3a3733',
  surface: '#15151f',
  surfaceHi: '#1d1d2a',
};

const font = {
  display: '"Inter", "SF Pro Display", system-ui, sans-serif',
  body: '"Inter", "SF Pro Text", system-ui, sans-serif',
  mono: '"JetBrains Mono", "SF Mono", ui-monospace, Menlo, monospace',
};

const fill = {
  width: '100%',
  height: '100%',
  background: palette.bg,
  color: palette.text,
  fontFamily: font.body,
  letterSpacing: '-0.012em',
  overflow: 'hidden',
  position: 'relative' as const,
};

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.display,
      fontSize: 184,
      fontWeight: 900,
      lineHeight: 0.96,
      letterSpacing: '-0.04em',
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
      fontWeight: 800,
      lineHeight: 1.05,
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h2>
);

const Eyebrow = ({ children, color }: { children: React.ReactNode; color?: string }) => (
  <div
    style={{
      fontFamily: font.mono,
      fontSize: 22,
      letterSpacing: '0.24em',
      textTransform: 'uppercase',
      color: color ?? palette.accent,
    }}
  >
    {children}
  </div>
);

const Footer = ({ code = 'NEON · 01' }: { code?: string }) => (
  <div
    style={{
      position: 'absolute',
      left: 120,
      right: 120,
      bottom: 80,
      display: 'flex',
      justifyContent: 'space-between',
      fontFamily: font.mono,
      fontSize: 22,
      letterSpacing: '0.22em',
      textTransform: 'uppercase',
      color: palette.muted,
    }}
  >
    <span>{code}</span>
    <span>01 / 02</span>
  </div>
);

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
      background:
        'radial-gradient(circle, rgba(255,107,53,0.22) 0%, rgba(255,107,53,0) 60%)',
      pointerEvents: 'none',
    }}
  />
);

const DottedGrid = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage:
        'radial-gradient(rgba(255,107,53,0.10) 1px, transparent 1px)',
      backgroundSize: '32px 32px',
      maskImage:
        'radial-gradient(ellipse at 70% 30%, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)',
      WebkitMaskImage:
        'radial-gradient(ellipse at 70% 30%, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 70%)',
      pointerEvents: 'none',
    }}
  />
);

const Card = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      background: palette.surface,
      border: `1px solid ${palette.dim}`,
      borderRadius: 16,
      padding: '40px 32px',
    }}
  >
    {children}
  </div>
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <DottedGrid />
    <Halo />
    <div
      style={{
        ...fill,
        padding: 120,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Eyebrow>// SIDE PROJECT · 2026</Eyebrow>
      <div style={{ height: 32 }} />
      <Title>
        把黑客松
        <br />
        搬進醫院
      </Title>
      <p
        style={{
          fontSize: 32,
          color: palette.muted,
          maxWidth: 1100,
          marginTop: 48,
          lineHeight: 1.6,
        }}
      >
        48 小時內和 12 位工程師為護理師打造一套交班系統 ——
        從使用者訪談到現場 demo,被三家醫院導入。
      </p>
    </div>
    <Footer code="MED·HACK · COVER" />
  </div>
);

// ─── Page 2 — Stats + reflection ──────────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <DottedGrid />
    <div
      style={{
        ...fill,
        padding: 120,
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 64,
        alignItems: 'center',
      }}
    >
      <div>
        <Eyebrow color={palette.accent2}>// OUTCOMES</Eyebrow>
        <div style={{ height: 32 }} />
        <SectionTitle>一個週末,</SectionTitle>
        <SectionTitle>三個改變。</SectionTitle>
        <p
          style={{
            fontSize: 28,
            color: palette.muted,
            lineHeight: 1.7,
            marginTop: 48,
            maxWidth: 720,
          }}
        >
          第一晚訪談 6 位護理師,第二晚寫 code,第三天上午 demo。
          我學到:真正的產品不是 demo 給評審,而是 demo 給使用者的那一刻。
        </p>
      </div>

      <div style={{ display: 'grid', gap: 24 }}>
        {[
          { num: '48h', label: '從零到 demo', accent: palette.accent },
          { num: '12', label: '位工程師跨校合作', accent: palette.accent2 },
          { num: '3', label: '家醫院實際導入', accent: palette.accent },
        ].map((stat) => (
          <Card key={stat.label}>
            <div
              style={{
                fontFamily: font.display,
                fontSize: 96,
                fontWeight: 900,
                color: stat.accent,
                lineHeight: 1,
                letterSpacing: '-0.03em',
              }}
            >
              {stat.num}
            </div>
            <div
              style={{
                fontFamily: font.mono,
                fontSize: 22,
                letterSpacing: '0.18em',
                textTransform: 'uppercase',
                color: palette.muted,
                marginTop: 16,
              }}
            >
              {stat.label}
            </div>
          </Card>
        ))}
      </div>
    </div>
    <Footer code="MED·HACK · STATS" />
  </div>
);

export default [Cover, Content];
