import type { Page } from '@open-slide/core';

// ─── Theme: Blueprint Doc (淺藍格 / 鋼藍字 / 琥珀) ───────────────────────────
// 與 themes/blueprint-doc.md 的 fixed components 保持 verbatim。

const palette = {
  bg: '#eef3fa',
  text: '#0f2a4a',
  accent: '#d97706',
  accent2: '#0369a1',
  muted: '#5b6b80',
  card: '#fbfdff',
  grid: 'rgba(15,42,74,0.07)',
  divider: '#cbd5e1',
};

const font = {
  mono: '"JetBrains Mono", "SF Mono", ui-monospace, monospace',
  body: '"Inter", "Noto Sans TC", system-ui, sans-serif',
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

const BlueprintGrid = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage:
        'linear-gradient(rgba(15,42,74,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(15,42,74,0.07) 1px, transparent 1px)',
      backgroundSize: '32px 32px',
      pointerEvents: 'none',
    }}
  />
);

const Title = ({ children }: { children: React.ReactNode }) => (
  <h1
    style={{
      fontFamily: font.mono,
      fontSize: 144,
      fontWeight: 700,
      lineHeight: 1.05,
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
      fontSize: 80,
      fontWeight: 700,
      lineHeight: 1.1,
      margin: 0,
      color: palette.text,
    }}
  >
    {children}
  </h2>
);

const SpecLabel = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      display: 'inline-block',
      fontFamily: font.mono,
      fontSize: 20,
      letterSpacing: '0.1em',
      color: palette.accent2,
      border: `1px solid ${palette.accent2}`,
      borderRadius: 4,
      padding: '6px 12px',
    }}
  >
    {children}
  </div>
);

const Footer = ({ spec = 'SPEC-001' }: { spec?: string }) => (
  <div
    style={{
      position: 'absolute',
      left: 120,
      right: 120,
      bottom: 80,
      display: 'flex',
      justifyContent: 'space-between',
      fontFamily: font.mono,
      fontSize: 20,
      letterSpacing: '0.1em',
      color: palette.muted,
      borderTop: `1px solid ${palette.divider}`,
      paddingTop: 24,
    }}
  >
    <span>SPEC · {spec}</span>
    <span>001 / 002</span>
  </div>
);

const CodeBlock = ({ children, language = 'py' }: { children: string; language?: string }) => (
  <div
    style={{
      background: palette.card,
      border: `1px solid ${palette.divider}`,
      borderRadius: 8,
      padding: '32px',
      fontFamily: font.mono,
      fontSize: 22,
      lineHeight: 1.6,
      color: palette.text,
    }}
  >
    <div
      style={{
        fontSize: 16,
        color: palette.muted,
        marginBottom: 16,
        letterSpacing: '0.1em',
        textTransform: 'uppercase',
      }}
    >
      {language}
    </div>
    <pre style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{children}</pre>
  </div>
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const Cover: Page = () => (
  <div style={fill}>
    <BlueprintGrid />
    <div
      style={{
        ...fill,
        padding: 120,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <SpecLabel>SPEC · ML-2026</SpecLabel>
      <div style={{ height: 40 }} />
      <Title>
        用隨機森林
        <br />
        預測 YouBike
        <br />
        站點缺車
      </Title>
      <p
        style={{
          fontSize: 30,
          color: palette.muted,
          maxWidth: 1100,
          marginTop: 48,
          lineHeight: 1.6,
        }}
      >
        以台北市 30 天即時資料訓練,RMSE = 2.31 ——
        並把模型包成 CLI 工具,被系學會拿去排班。
      </p>
    </div>
    <Footer spec="ML-2026" />
  </div>
);

// ─── Page 2 — Code + results ─────────────────────────────────────────────────
const Content: Page = () => (
  <div style={fill}>
    <BlueprintGrid />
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
        <SpecLabel>SPEC · METRICS</SpecLabel>
        <div style={{ height: 32 }} />
        <SectionTitle>三組指標,</SectionTitle>
        <SectionTitle>一張表。</SectionTitle>
        <p
          style={{
            fontSize: 28,
            color: palette.muted,
            lineHeight: 1.7,
            marginTop: 48,
          }}
        >
          baseline(線性回歸)→ 改善 1 → 改善 2
          的 RMSE / MAE / R² 比較,顯示加入「天氣 × 尖峰 × 站點歷史」三類特徵後,模型顯著上升。
        </p>
      </div>
      <CodeBlock language="python">
{`from sklearn.ensemble import
    RandomForestRegressor

model = RandomForestRegressor(
    n_estimators=400,
    max_depth=18,
    min_samples_leaf=4,
    n_jobs=-1,
)
model.fit(X_train, y_train)
pred = model.predict(X_test)

# RMSE = 2.31
# MAE  = 1.74
# R²   = 0.83`}
      </CodeBlock>
    </div>
    <Footer spec="ML-2026 / METRICS" />
  </div>
);

export default [Cover, Content];
