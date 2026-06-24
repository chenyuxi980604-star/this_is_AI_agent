import type { Page } from '@open-slide/core';

// ─── Theme: Terminal Dev (深綠 / 螢幕綠 / 琥珀) ─────────────────────────────
// 與 themes/terminal-dev.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#0d1117',
  text: '#c9d1d9',
  accent: '#7ee787',
  accent2: '#ffa657',
  accent3: '#79c0ff',
  muted: '#6e7681',
  divider: '#30363d',
  card: '#161b22',
};

const font = {
  mono: '"JetBrains Mono", "Fira Code", "SF Mono", ui-monospace, monospace',
};

const fill = {
  width: '100%',
  height: '100%',
  background: palette.bg,
  color: palette.text,
  fontFamily: font.mono,
  letterSpacing: '0',
  overflow: 'hidden',
  position: 'relative' as const,
};

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.mono,
      fontSize: 132,
      fontWeight: 700,
      lineHeight: 1.1,
      letterSpacing: '-0.02em',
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
      fontFamily: font.mono,
      fontSize: 72,
      fontWeight: 700,
      lineHeight: 1.1,
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h2>
);

const Prompt = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontFamily: font.mono,
      fontSize: 26,
      color: palette.text,
    }}
  >
    <span style={{ color: palette.accent2 }}>~/portfolio $ </span>
    <span style={{ color: palette.accent }}>{children}</span>
  </div>
);

const Footer = () => (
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
      color: palette.muted,
      borderTop: `1px solid ${palette.divider}`,
      paddingTop: 24,
    }}
  >
    <span>
      ~/portfolio $ <span style={{ color: palette.accent }}>ls slides/</span>
    </span>
    <span style={{ color: palette.accent2 }}>[1/2]</span>
  </div>
);

const AsciiFrame = ({ title, children }: { title: string; children: React.ReactNode }) => (
  <div
    style={{
      border: `1px solid ${palette.divider}`,
      borderRadius: 8,
      background: palette.card,
      overflow: 'hidden',
    }}
  >
    <div
      style={{
        background: palette.bg,
        borderBottom: `1px solid ${palette.divider}`,
        padding: '12px 24px',
        fontFamily: font.mono,
        fontSize: 22,
        color: palette.accent2,
        letterSpacing: '0.05em',
      }}
    >
      ┌─ {title} ─────────────────────────────────┐
    </div>
    <div
      style={{
        padding: 32,
        fontFamily: font.mono,
        fontSize: 26,
        lineHeight: 1.7,
        color: palette.text,
      }}
    >
      {children}
    </div>
  </div>
);

type LogLevel = 'info' | 'ok' | 'warn' | 'err';
const LogLine = ({ level = 'info', text }: { level?: LogLevel; text: string }) => {
  const color = {
    info: palette.accent3,
    ok: palette.accent,
    warn: palette.accent2,
    err: '#ff7b72',
  }[level];
  const tag = {
    info: 'INFO',
    ok: ' OK ',
    warn: 'WARN',
    err: ' ERR',
  }[level];
  return (
    <div
      style={{
        fontFamily: font.mono,
        fontSize: 24,
        color: palette.text,
        lineHeight: 1.7,
      }}
    >
      <span style={{ color }}>[{tag}]</span> {text}
    </div>
  );
};

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <div
      style={{
        ...fill,
        padding: 120,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Prompt>cat ./about-me.txt</Prompt>
      <div style={{ height: 40 }} />
      <Title>
        $ whoami
        <br />
        <span style={{ color: palette.accent }}>→ 一個在終端機裡</span>
        <br />
        <span style={{ color: palette.accent }}>長大的高中生</span>
      </Title>
      <p
        style={{
          fontSize: 28,
          color: palette.muted,
          maxWidth: 1100,
          marginTop: 48,
          lineHeight: 1.7,
        }}
      >
        從高一第一個 bash script,到高三自己寫的 CI/CD pipeline ——
        這份簡報是我對「為什麼我想讀資工」的逐行回應。
      </p>
    </div>
    <Footer />
  </div>
);

// ─── Page 2 — Log + ASCII frame ───────────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <div
      style={{
        ...fill,
        padding: 120,
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 48,
        alignItems: 'center',
      }}
    >
      <div>
        <Prompt>tail -f ./build.log</Prompt>
        <div style={{ height: 32 }} />
        <AsciiFrame title="CI · portfolio-2026">
          <LogLine level="info" text="loading slides/..." />
          <LogLine level="ok" text="rendered Cover (1920x1080)" />
          <LogLine level="ok" text="rendered Content (1920x1080)" />
          <LogLine level="warn" text="no audio assets — skipping TTS" />
          <LogLine level="ok" text="build complete: 2 pages" />
        </AsciiFrame>
      </div>
      <div>
        <SectionTitle>3 commits</SectionTitle>
        <SectionTitle>1 pipeline</SectionTitle>
        <p
          style={{
            fontSize: 28,
            color: palette.muted,
            lineHeight: 1.7,
            marginTop: 48,
          }}
        >
          高三那年我把自己寫的 6 個小工具接上 GitHub Actions,跑一條完整的 CI ——
          從此我理解:寫 code 是開始,讓 code 活著才是工程。
        </p>
      </div>
    </div>
    <Footer />
  </div>
);

export default [Cover, Content];
