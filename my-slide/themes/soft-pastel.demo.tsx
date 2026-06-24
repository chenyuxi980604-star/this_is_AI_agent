import type { Page } from '@open-slide/core';

// ─── Theme: Soft Pastel (米黃 / 焦糖棕 / 鼠尾草綠) ───────────────────────────
// 與 themes/soft-pastel.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#fbf3e4',
  text: '#3a2a1f',
  accent: '#7a9e6a',
  accent2: '#e8a87c',
  muted: '#9a8675',
  card: '#fef9eb',
  cardHi: '#f5e9c8',
  divider: '#e3d4b0',
};

const font = {
  display: '"Quicksand", "Noto Sans TC Rounded", system-ui, sans-serif',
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

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.display,
      fontSize: 168,
      fontWeight: 700,
      lineHeight: 1.08,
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

const Eyebrow = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 12,
      background: palette.accent,
      color: palette.bg,
      borderRadius: 999,
      padding: '8px 24px',
      fontSize: 22,
      fontWeight: 600,
    }}
  >
    <span
      style={{
        width: 8,
        height: 8,
        background: palette.bg,
        borderRadius: '50%',
      }}
    />
    {children}
  </div>
);

const Footer = ({ label = 'CHAPTER' }: { label?: string }) => (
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
      color: palette.muted,
    }}
  >
    <span
      style={{
        background: palette.cardHi,
        borderRadius: 999,
        padding: '8px 24px',
        fontWeight: 600,
      }}
    >
      {label}
    </span>
    <span>01 / 02</span>
  </div>
);

const SoftCard = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      background: palette.card,
      border: `1px solid ${palette.divider}`,
      borderRadius: 24,
      padding: '40px 32px',
    }}
  >
    {children}
  </div>
);

// 手繪風 blob — radial gradient
const Blob = () => (
  <div
    style={{
      position: 'absolute',
      right: -120,
      top: -120,
      width: 900,
      height: 900,
      borderRadius: '50%',
      background:
        'radial-gradient(circle, rgba(122,158,106,0.18) 0%, rgba(122,158,106,0) 60%)',
      pointerEvents: 'none',
    }}
  />
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <Blob />
    <div
      style={{
        ...fill,
        padding: 140,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Eyebrow>服務學習 · 偏鄉課輔</Eyebrow>
      <div style={{ height: 40 }} />
      <Title>
        陪伴,是
        <br />
        最漫長的
        <br />
        學習。
      </Title>
      <p
        style={{
          fontSize: 32,
          color: palette.muted,
          maxWidth: 1000,
          marginTop: 48,
          lineHeight: 1.7,
        }}
      >
        兩年、十六個週末、四十個孩子的作業本 ——
        我才學會放下「教」的心,變成「在」的人。
      </p>
    </div>
    <Footer label="CHAPTER · 服務學習" />
  </div>
);

// ─── Page 2 — Three cards ─────────────────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <div
      style={{
        ...fill,
        padding: 140,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <SectionTitle>三件我以為對,</SectionTitle>
      <SectionTitle>後來才知道不對的事。</SectionTitle>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(3, 1fr)',
          gap: 32,
          marginTop: 80,
        }}
      >
        {[
          {
            tag: '01',
            title: '我以為要備課',
            body: '孩子只想說今天午餐的肉很好吃。原來「在」比「教」重要。',
          },
          {
            tag: '02',
            title: '我以為要耐心',
            body: '耐心會累。重點是累的時候,有沒有人能一起重新開始。',
          },
          {
            tag: '03',
            title: '我以為只是付出',
            body: '回頭看,我獲得的是「被需要」這件事本身的重量。',
          },
        ].map((card) => (
          <SoftCard key={card.tag}>
            <div
              style={{
                fontSize: 22,
                color: palette.accent2,
                fontWeight: 700,
                letterSpacing: '0.1em',
              }}
            >
              {card.tag}
            </div>
            <h3
              style={{
                fontFamily: font.display,
                fontSize: 36,
                fontWeight: 700,
                margin: '16px 0',
                color: palette.text,
              }}
            >
              {card.title}
            </h3>
            <p
              style={{
                fontSize: 26,
                color: palette.muted,
                lineHeight: 1.7,
                margin: 0,
              }}
            >
              {card.body}
            </p>
          </SoftCard>
        ))}
      </div>
    </div>
    <Footer label="CHAPTER · 反思" />
  </div>
);

export default [Cover, Content];
