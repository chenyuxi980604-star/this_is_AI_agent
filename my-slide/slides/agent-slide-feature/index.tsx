import type { DesignSystem, Page, SlideMeta, SlideTransition } from '@open-slide/core';

export const design: DesignSystem = {
  palette: {
    bg: '#0b1020',
    text: '#f7f9fc',
    accent: '#45d6b5',
  },
  fonts: {
    display: '"Inter", "SF Pro Display", system-ui, -apple-system, sans-serif',
    body: '"Inter", "SF Pro Text", system-ui, -apple-system, sans-serif',
  },
  typeScale: {
    hero: 154,
    body: 34,
  },
  radius: 18,
};

const palette = {
  bg: design.palette.bg,
  text: design.palette.text,
  accent: design.palette.accent,
  ink: '#101828',
  cyan: '#70c7ff',
  violet: '#a78bfa',
  coral: '#ff8f70',
  amber: '#ffd166',
  muted: '#a8b3c7',
  dim: '#68758f',
  panel: '#111a2e',
  panelHi: '#17243d',
  paper: '#eef6ff',
  line: 'rgba(255,255,255,0.11)',
  lineBright: 'rgba(255,255,255,0.22)',
};

const font = {
  display: design.fonts.display,
  body: design.fonts.body,
  mono: '"JetBrains Mono", "SF Mono", Consolas, monospace',
};

const fill = {
  width: '100%',
  height: '100%',
  background: 'var(--osd-bg)',
  color: 'var(--osd-text)',
  fontFamily: 'var(--osd-font-body)',
  overflow: 'hidden',
  position: 'relative' as const,
};

const styles = `
  @keyframes feature-fade-up {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
  }
  @keyframes feature-drift {
    0%, 100% { transform: translate3d(0, 0, 0); }
    50% { transform: translate3d(0, -10px, 0); }
  }
  @keyframes feature-scan {
    from { transform: translateX(-100%); opacity: 0; }
    20%, 80% { opacity: 1; }
    to { transform: translateX(100%); opacity: 0; }
  }
  .feature-fade {
    opacity: 0;
    animation: feature-fade-up .72s cubic-bezier(.2,.7,.2,1) forwards;
  }
  .feature-drift {
    animation: feature-drift 4.8s ease-in-out infinite;
  }
  .feature-scan::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent, rgba(112,199,255,.18), transparent);
    animation: feature-scan 3.2s ease-in-out infinite;
  }
`;

const Styles = () => <style>{styles}</style>;

export const transition: SlideTransition = {
  duration: 220,
  exit: {
    duration: 150,
    easing: 'cubic-bezier(0.4, 0, 1, 1)',
    keyframes: [
      { opacity: 1, transform: 'translateY(0)' },
      { opacity: 0, transform: 'translateY(-5px)' },
    ],
  },
  enter: {
    duration: 220,
    delay: 70,
    easing: 'cubic-bezier(0, 0, 0.2, 1)',
    keyframes: [
      { opacity: 0, transform: 'translateY(7px)' },
      { opacity: 1, transform: 'translateY(0)' },
    ],
  },
};

const Grid = () => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      backgroundImage:
        'linear-gradient(rgba(255,255,255,.04) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.04) 1px, transparent 1px)',
      backgroundSize: '80px 80px',
      maskImage: 'radial-gradient(circle at 55% 45%, black 0%, transparent 72%)',
      WebkitMaskImage: 'radial-gradient(circle at 55% 45%, black 0%, transparent 72%)',
    }}
  />
);

const SoftShape = ({
  color,
  left,
  top,
  width,
  height,
  delay = 0,
}: {
  color: string;
  left: number;
  top: number;
  width: number;
  height: number;
  delay?: number;
}) => (
  <div
    className="feature-drift"
    style={{
      position: 'absolute',
      left,
      top,
      width,
      height,
      borderRadius: 28,
      background: color,
      opacity: 0.18,
      filter: 'blur(2px)',
      animationDelay: `${delay}s`,
    }}
  />
);

const Eyebrow = ({ children }: { children: React.ReactNode }) => (
  <div
    style={{
      fontFamily: font.mono,
      fontSize: 22,
      letterSpacing: '0.16em',
      textTransform: 'uppercase',
      color: 'var(--osd-accent)',
    }}
  >
    {children}
  </div>
);

const Shell = ({ children }: { children: React.ReactNode }) => (
  <div style={fill}>
    <Styles />
    <Grid />
    <SoftShape color={palette.cyan} left={1320} top={120} width={360} height={170} />
    <SoftShape color={palette.violet} left={1220} top={760} width={520} height={160} delay={0.8} />
    <SoftShape color={palette.accent} left={110} top={830} width={300} height={120} delay={1.2} />
    {children}
  </div>
);

const PageTitle = ({
  eyebrow,
  title,
  accent,
}: {
  eyebrow: string;
  title: string;
  accent?: string;
}) => (
  <div className="feature-fade">
    <Eyebrow>{eyebrow}</Eyebrow>
    <h2
      style={{
        margin: '22px 0 0',
        fontFamily: 'var(--osd-font-display)',
        fontSize: 88,
        fontWeight: 760,
        lineHeight: 1.03,
        letterSpacing: '-0.035em',
        maxWidth: 1160,
      }}
    >
      {title}
      {accent && <span style={{ color: 'var(--osd-accent)' }}> {accent}</span>}
    </h2>
  </div>
);

const MetricCard = ({
  number,
  label,
  note,
  color,
  delay = 0,
}: {
  number: string;
  label: string;
  note: string;
  color: string;
  delay?: number;
}) => (
  <div
    className="feature-fade"
    style={{
      animationDelay: `${delay}s`,
      flex: 1,
      minHeight: 0,
      padding: '38px 40px',
      borderRadius: 'var(--osd-radius)',
      border: `1px solid ${palette.line}`,
      background: `linear-gradient(160deg, ${color}24, rgba(17,26,46,.92))`,
      display: 'flex',
      flexDirection: 'column',
      justifyContent: 'space-between',
    }}
  >
    <div style={{ fontFamily: font.display, fontSize: 92, fontWeight: 780, color }}>{number}</div>
    <div>
      <div style={{ fontSize: 34, fontWeight: 700, marginBottom: 10 }}>{label}</div>
      <div style={{ fontSize: 24, lineHeight: 1.45, color: palette.muted }}>{note}</div>
    </div>
  </div>
);

const WorkflowStep = ({
  index,
  title,
  detail,
  color,
  delay = 0,
}: {
  index: string;
  title: string;
  detail: string;
  color: string;
  delay?: number;
}) => (
  <div
    className="feature-fade"
    style={{
      animationDelay: `${delay}s`,
      display: 'grid',
      gridTemplateColumns: '98px 1fr',
      gap: 26,
      alignItems: 'center',
      padding: '28px 32px',
      borderRadius: 'var(--osd-radius)',
      border: `1px solid ${palette.line}`,
      background: palette.panel,
    }}
  >
    <div
      style={{
        width: 78,
        height: 78,
        borderRadius: 20,
        display: 'grid',
        placeItems: 'center',
        background: `${color}22`,
        color,
        fontFamily: font.mono,
        fontSize: 28,
        fontWeight: 700,
      }}
    >
      {index}
    </div>
    <div>
      <div style={{ fontSize: 34, fontWeight: 720, marginBottom: 8 }}>{title}</div>
      <div style={{ fontSize: 25, lineHeight: 1.4, color: palette.muted }}>{detail}</div>
    </div>
  </div>
);

const FeaturePill = ({
  title,
  text,
  color,
  delay = 0,
}: {
  title: string;
  text: string;
  color: string;
  delay?: number;
}) => (
  <div
    className="feature-fade"
    style={{
      animationDelay: `${delay}s`,
      padding: '30px 34px',
      borderRadius: 'var(--osd-radius)',
      border: `1px solid ${palette.line}`,
      background: `linear-gradient(135deg, ${color}1f, rgba(17,26,46,.86))`,
      minHeight: 185,
    }}
  >
    <div style={{ color, fontSize: 30, fontWeight: 760, marginBottom: 14 }}>{title}</div>
    <div style={{ color: palette.muted, fontSize: 25, lineHeight: 1.42 }}>{text}</div>
  </div>
);

const PromptWindow = () => (
  <div
    className="feature-fade"
    style={{
      animationDelay: '.28s',
      height: 500,
      borderRadius: 'var(--osd-radius)',
      border: `1px solid ${palette.lineBright}`,
      background: palette.panel,
      boxShadow: '0 42px 90px rgba(0,0,0,.35)',
      overflow: 'hidden',
    }}
  >
    <div
      style={{
        height: 58,
        background: palette.panelHi,
        borderBottom: `1px solid ${palette.line}`,
        display: 'flex',
        alignItems: 'center',
        padding: '0 24px',
        gap: 12,
      }}
    >
      <span style={{ width: 14, height: 14, borderRadius: '50%', background: palette.coral }} />
      <span style={{ width: 14, height: 14, borderRadius: '50%', background: palette.amber }} />
      <span style={{ width: 14, height: 14, borderRadius: '50%', background: palette.accent }} />
      <span style={{ marginLeft: 20, fontFamily: font.mono, fontSize: 20, color: palette.dim }}>
        agent-session
      </span>
    </div>
    <div style={{ padding: '34px 40px', fontFamily: font.mono }}>
      <div style={{ fontSize: 24, color: palette.dim, marginBottom: 24 }}>you</div>
      <div style={{ fontSize: 30, lineHeight: 1.45 }}>
        幫我生成一份關於功能本身的介紹簡報
      </div>
      <div style={{ height: 34 }} />
      <div style={{ fontSize: 24, color: 'var(--osd-accent)', marginBottom: 18 }}>codex</div>
      <div style={{ position: 'relative', overflow: 'hidden', borderRadius: 14 }}>
        <div
          className="feature-scan"
          style={{
            position: 'relative',
            padding: '22px 26px',
            background: 'rgba(69,214,181,.10)',
            border: `1px solid rgba(69,214,181,.28)`,
            fontSize: 26,
            color: palette.paper,
          }}
        >
          已建立 6 頁、可編輯、可熱重載的 React 投影片。
        </div>
      </div>
    </div>
  </div>
);

const Cover: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '132px 150px',
        display: 'grid',
        gridTemplateColumns: '1.05fr .95fr',
        gap: 74,
        alignItems: 'center',
      }}
    >
      <div>
        <Eyebrow>AI slide generation</Eyebrow>
        <h1
          className="feature-fade"
          style={{
            animationDelay: '.12s',
            margin: '30px 0 36px',
            fontFamily: 'var(--osd-font-display)',
            fontSize: 'var(--osd-size-hero)',
            fontWeight: 800,
            lineHeight: .92,
            letterSpacing: '-0.055em',
          }}
        >
          用一句話，
          <br />
          生成一份
          <br />
          <span style={{ color: 'var(--osd-accent)' }}>可編輯簡報。</span>
        </h1>
        <p
          className="feature-fade"
          style={{
            animationDelay: '.28s',
            margin: 0,
            maxWidth: 880,
            fontSize: 'var(--osd-size-body)',
            lineHeight: 1.45,
            color: palette.muted,
          }}
        >
          這個功能把需求、設計方向與 open-slide 檔案結構串起來，讓 agent 直接產出可熱重載的投影片。
        </p>
      </div>
      <PromptWindow />
    </div>
  </Shell>
);

const Value: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '118px 138px',
        display: 'flex',
        flexDirection: 'column',
        gap: 64,
      }}
    >
      <PageTitle eyebrow="01 / value" title="功能的重點不是產圖，而是" accent="產出可工作的檔案。" />
      <div style={{ flex: 1, display: 'flex', gap: 30, minHeight: 0 }}>
        <MetricCard
          number="01"
          label="從需求到結構"
          note="先把主題拆成頁面角色，再寫成一頁一想法的簡報節奏。"
          color={palette.accent}
          delay={0.12}
        />
        <MetricCard
          number="02"
          label="從設計到元件"
          note="用 React 元件、設計 token、固定畫布維持版面一致。"
          color={palette.cyan}
          delay={0.22}
        />
        <MetricCard
          number="03"
          label="從檔案到預覽"
          note="寫入 slides/<id>/index.tsx，dev server 立即熱重載。"
          color={palette.violet}
          delay={0.32}
        />
      </div>
    </div>
  </Shell>
);

const Flow: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '105px 132px',
        display: 'grid',
        gridTemplateColumns: '.92fr 1.08fr',
        gap: 72,
        alignItems: 'center',
      }}
    >
      <div>
        <PageTitle eyebrow="02 / workflow" title="一條很短的路徑，從 prompt 到 deck。" />
        <p
          className="feature-fade"
          style={{
            animationDelay: '.18s',
            marginTop: 32,
            fontSize: 31,
            lineHeight: 1.48,
            color: palette.muted,
            maxWidth: 690,
          }}
        >
          Agent 不只是吐出文字，而是讀規範、選結構、寫程式、檢查版面，最後交給你繼續調整。
        </p>
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 22 }}>
        <WorkflowStep
          index="1"
          title="理解需求"
          detail="主題、受眾、頁數、文字密度與動效會先變成設計約束。"
          color={palette.accent}
          delay={0.1}
        />
        <WorkflowStep
          index="2"
          title="生成頁面"
          detail="每一頁都是零參數 React component，固定在 1920 x 1080 畫布內。"
          color={palette.cyan}
          delay={0.2}
        />
        <WorkflowStep
          index="3"
          title="交付可改"
          detail="Design panel、Inspector、檔案系統與 Git 都能接手後續調整。"
          color={palette.violet}
          delay={0.3}
        />
      </div>
    </div>
  </Shell>
);

const Editing: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '105px 130px',
        display: 'flex',
        flexDirection: 'column',
        gap: 52,
      }}
    >
      <PageTitle eyebrow="03 / editable" title="生成之後，簡報仍然是你的。" />
      <div
        style={{
          flex: 1,
          display: 'grid',
          gridTemplateColumns: '1fr 1fr 1fr',
          gap: 28,
          minHeight: 0,
        }}
      >
        <FeaturePill
          title="Design tokens"
          text="顏色、字體、hero/body 字級與圓角集中在 design const，方便從面板微調。"
          color={palette.accent}
          delay={0.1}
        />
        <FeaturePill
          title="Inspector edits"
          text="頁面由明確 JSX 節點組成，後續可以點選元素、套用註解、精修內容。"
          color={palette.cyan}
          delay={0.2}
        />
        <FeaturePill
          title="Git-native"
          text="所有內容都是 repo 裡的 .tsx 檔；可以 diff、review、commit、回復。"
          color={palette.violet}
          delay={0.3}
        />
        <FeaturePill
          title="Hot reload"
          text="一改檔案，瀏覽器就更新；簡報製作變成快速迭代，而不是反覆匯出。"
          color={palette.amber}
          delay={0.4}
        />
        <FeaturePill
          title="Asset aware"
          text="需要真實截圖或照片時，可留下 ImagePlaceholder 等你替換。"
          color={palette.coral}
          delay={0.5}
        />
        <FeaturePill
          title="Framework light"
          text="不綁死模板；每頁就是 React，視覺風格可以跟題目一起長出來。"
          color={palette.paper}
          delay={0.6}
        />
      </div>
    </div>
  </Shell>
);

const UseCases: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '112px 140px',
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 74,
        alignItems: 'center',
      }}
    >
      <div>
        <PageTitle eyebrow="04 / use cases" title="適合用在需要快速說清楚的時刻。" />
      </div>
      <div
        className="feature-fade"
        style={{
          animationDelay: '.22s',
          display: 'grid',
          gridTemplateColumns: '1fr',
          gap: 22,
        }}
      >
        <div style={{ padding: 34, borderRadius: 20, background: palette.paper, color: palette.ink }}>
          <div style={{ fontSize: 36, fontWeight: 780, marginBottom: 10 }}>功能介紹</div>
          <div style={{ fontSize: 25, lineHeight: 1.42 }}>把抽象能力拆成價值、流程、差異與下一步。</div>
        </div>
        <div style={{ padding: 34, borderRadius: 20, background: '#dff9ee', color: palette.ink }}>
          <div style={{ fontSize: 36, fontWeight: 780, marginBottom: 10 }}>教學工作坊</div>
          <div style={{ fontSize: 25, lineHeight: 1.42 }}>把步驟、規範與範例整理成可現場演示的 deck。</div>
        </div>
        <div style={{ padding: 34, borderRadius: 20, background: '#f4e7ff', color: palette.ink }}>
          <div style={{ fontSize: 36, fontWeight: 780, marginBottom: 10 }}>專案提案</div>
          <div style={{ fontSize: 25, lineHeight: 1.42 }}>先做出一版有節奏的故事線，再交給團隊修稿。</div>
        </div>
      </div>
    </div>
  </Shell>
);

const Closing: Page = () => (
  <Shell>
    <div
      style={{
        position: 'absolute',
        inset: 0,
        padding: '132px 150px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
      }}
    >
      <Eyebrow>05 / takeaway</Eyebrow>
      <h2
        className="feature-fade"
        style={{
          animationDelay: '.12s',
          margin: '30px 0 34px',
          fontFamily: 'var(--osd-font-display)',
          fontSize: 134,
          fontWeight: 820,
          lineHeight: .95,
          letterSpacing: '-0.05em',
          maxWidth: 1320,
        }}
      >
        把簡報當成
        <br />
        <span style={{ color: 'var(--osd-accent)' }}>可協作的程式碼。</span>
      </h2>
      <p
        className="feature-fade"
        style={{
          animationDelay: '.28s',
          margin: 0,
          maxWidth: 1100,
          fontSize: 38,
          lineHeight: 1.45,
          color: palette.muted,
        }}
      >
        你負責方向，agent 負責把第一版做成可預覽、可修改、可追蹤的檔案。
      </p>
    </div>
  </Shell>
);

export const meta: SlideMeta = {
  title: 'AI slide generation feature',
  createdAt: '2026-06-10T07:02:49.522Z',
};

export default [Cover, Value, Flow, Editing, UseCases, Closing] satisfies Page[];
