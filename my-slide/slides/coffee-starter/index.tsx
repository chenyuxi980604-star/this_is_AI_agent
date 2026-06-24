// filepath: my-slide/slides/coffee-starter/index.tsx
import type { DesignSystem, Page, SlideMeta } from '@open-slide/core';

// ─── Panel-tweakable design tokens ────────────────────────────────────────────
export const design: DesignSystem = {
  palette: {
    bg: '#0c0c14',
    text: '#f4ecdc',
    accent: '#ff6b35',
  },
  fonts: {
    display: '"Inter", "SF Pro Display", system-ui, -apple-system, sans-serif',
    body: '"Inter", "SF Pro Display", system-ui, -apple-system, sans-serif',
  },
  typeScale: {
    hero: 168,
    body: 32,
  },
  radius: 12,
};

// ─── Local constants (mirror of design tokens + extended palette) ─────────────
const palette = {
  bg: design.palette.bg,
  surface: '#15151f',
  surfaceHi: '#1d1d2a',
  surfaceMax: '#262636',
  border: 'rgba(255,255,255,0.07)',
  borderBright: 'rgba(255,255,255,0.14)',
  text: design.palette.text,
  textSoft: '#c8c0b3',
  muted: '#7a7367',
  dim: '#3a3733',
  accent: design.palette.accent,
  accentSoft: '#ffb98a',
  accentDim: 'rgba(255,107,53,0.18)',
  gold: '#e8c468',
  mint: '#5fe0c0',
  shadow: '0 24px 60px rgba(0,0,0,0.55), 0 2px 0 rgba(255,255,255,0.03) inset',
  glow: '0 0 80px rgba(255,107,53,0.35)',
};

const font = {
  display: design.fonts.display,
  body: design.fonts.body,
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

// ─── Shared chrome ────────────────────────────────────────────────────────────
const Eyebrow = ({ children, color }: { children: React.ReactNode; color?: string }) => (
  <div
    style={{
      fontFamily: font.mono,
      fontSize: 22,
      letterSpacing: '0.22em',
      textTransform: 'uppercase',
      color: color ?? palette.accent,
    }}
  >
    {children}
  </div>
);

const PageNumber = ({ n, total }: { n: number; total: number }) => (
  <div
    style={{
      position: 'absolute',
      right: 120,
      bottom: 96,
      fontFamily: font.mono,
      fontSize: 20,
      letterSpacing: '0.2em',
      color: palette.muted,
    }}
  >
    {String(n).padStart(2, '0')} / {String(total).padStart(2, '0')}
  </div>
);

const FooterMark = () => (
  <div
    style={{
      position: 'absolute',
      left: 120,
      bottom: 96,
      fontFamily: font.mono,
      fontSize: 20,
      letterSpacing: '0.2em',
      color: palette.muted,
    }}
  >
    COFFEE · 101
  </div>
);

// Subtle dotted grid background — coffee+neon vibe
const Dots = () => (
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

// Simple cup-of-steam SVG motif (no external assets)
const SteamMotif = ({ x, y, size = 200 }: { x: number; y: number; size?: number }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 200 200"
    style={{ position: 'absolute', left: x, top: y, opacity: 0.85 }}
  >
    <defs>
      <linearGradient id="steamG" x1="0" x2="0" y1="0" y2="1">
        <stop offset="0" stopColor={palette.accent} stopOpacity="0" />
        <stop offset="1" stopColor={palette.accent} stopOpacity="0.55" />
      </linearGradient>
      <radialGradient id="cupG" cx="0.5" cy="0.4" r="0.7">
        <stop offset="0" stopColor="#3a2a1f" />
        <stop offset="1" stopColor="#1a120c" />
      </radialGradient>
    </defs>
    {/* steam wisps */}
    <path
      d="M70 30 Q 60 50 75 70 Q 90 90 70 110"
      stroke="url(#steamG)"
      strokeWidth="3"
      fill="none"
      strokeLinecap="round"
    />
    <path
      d="M100 20 Q 90 40 105 60 Q 120 80 100 100"
      stroke="url(#steamG)"
      strokeWidth="3"
      fill="none"
      strokeLinecap="round"
    />
    <path
      d="M130 30 Q 120 50 135 70 Q 150 90 130 110"
      stroke="url(#steamG)"
      strokeWidth="3"
      fill="none"
      strokeLinecap="round"
    />
    {/* cup */}
    <ellipse cx="100" cy="135" rx="55" ry="10" fill="#000" opacity="0.4" />
    <path
      d="M50 110 L 60 175 Q 62 185 75 185 L 125 185 Q 138 185 140 175 L 150 110 Z"
      fill="url(#cupG)"
      stroke={palette.accent}
      strokeWidth="1.5"
    />
    <ellipse cx="100" cy="110" rx="50" ry="9" fill="#1a120c" stroke={palette.accent} strokeWidth="1.5" />
    {/* saucer */}
    <ellipse cx="100" cy="192" rx="70" ry="6" fill="#1a120c" stroke={palette.accent} strokeWidth="1" opacity="0.8" />
  </svg>
);

// ─── Page 1 — Cover ───────────────────────────────────────────────────────────
const TOTAL = 8;

const Cover: Page = () => (
  <div style={fill}>
    <Dots />
    {/* radial accent halo behind the title */}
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
    <SteamMotif x={1380} y={340} size={380} />
    <FooterMark />
    <PageNumber n={1} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 220 }}>
      <Eyebrow>COFFEE · 101</Eyebrow>
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 300,
        fontFamily: font.display,
        fontSize: 196,
        fontWeight: 800,
        lineHeight: 1.05,
        letterSpacing: '-0.03em',
        maxWidth: 1100,
      }}
    >
      從豆子
      <br />
      <span style={{ color: palette.accent }}>到杯子</span>
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 820,
        fontFamily: font.body,
        fontSize: 32,
        color: palette.textSoft,
        maxWidth: 800,
        lineHeight: 1.5,
      }}
    >
      一杯咖啡的完整旅程 ——
      <br />
      品種、烘焙、沖煮、品飲的四個章節。
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        bottom: 200,
        display: 'flex',
        gap: 24,
        alignItems: 'center',
      }}
    >
      <div style={{ width: 56, height: 2, background: palette.accent }} />
      <span
        style={{
          fontFamily: font.mono,
          fontSize: 22,
          letterSpacing: '0.18em',
          color: palette.muted,
          textTransform: 'uppercase',
        }}
      >
        A Beginner&rsquo;s Field Guide
      </span>
    </div>
  </div>
);

// ─── Page 2 — Agenda ──────────────────────────────────────────────────────────
const agendaItems = [
  { n: '01', title: '兩種豆 · 兩種性格', sub: 'Arabica 與 Robusta 的差異比較' },
  { n: '02', title: '從淺焙到深焙', sub: '同一顆豆 · 五種表情' },
  { n: '03', title: '五種沖煮方式', sub: 'Espresso · Pour-over · French Press · AeroPress · Cold Brew' },
  { n: '04', title: '四步品飲法', sub: '看 · 聞 · 啜 · 嚐' },
];

const Agenda: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={2} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>AGENDA</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      今天我們會聊什麼
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 332,
        fontFamily: font.body,
        fontSize: 26,
        color: palette.muted,
        letterSpacing: '0.05em',
      }}
    >
      Four chapters · one cup of coffee
    </div>

    {/* list */}
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 440,
        width: 1600,
        display: 'flex',
        flexDirection: 'column',
        gap: 20,
      }}
    >
      {agendaItems.map((it, i) => (
        <div
          key={it.n}
          style={{
            display: 'flex',
            alignItems: 'baseline',
            gap: 40,
            padding: '20px 0',
            borderBottom:
              i === agendaItems.length - 1 ? `1px solid ${palette.border}` : `1px solid ${palette.border}`,
          }}
        >
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 28,
              color: palette.accent,
              width: 70,
              letterSpacing: '0.05em',
            }}
          >
            {it.n}
          </div>
          <div
            style={{
              fontFamily: font.display,
              fontSize: 48,
              fontWeight: 700,
              color: palette.text,
              width: 720,
              letterSpacing: '-0.02em',
            }}
          >
            {it.title}
          </div>
          <div
            style={{
              fontFamily: font.body,
              fontSize: 24,
              color: palette.textSoft,
              flex: 1,
              textAlign: 'right',
            }}
          >
            {it.sub}
          </div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Page 3 — Species (Arabica vs Robusta) ────────────────────────────────────
const speciesRows: Array<{ label: string; a: string; r: string }> = [
  { label: '學名', a: 'Coffea arabica', r: 'Coffea canephora' },
  { label: '適合海拔', a: '600 – 2,200 m', r: '0 – 800 m' },
  { label: '咖啡因含量', a: '~ 1.2 %', r: '~ 2.4 %' },
  { label: '脂肪 / 糖分', a: '高 · 約 60%', r: '低 · 約 40%' },
  { label: '風味輪廓', a: '酸甜 · 花果 · 細膩', r: '厚重 · 苦澀 · 穀物' },
  { label: '常見用途', a: '手沖 · 精品單品', r: '義式配方 · 即溶 · 罐裝' },
  { label: '全球產量佔比', a: '約 60 – 70 %', r: '約 30 – 40 %' },
];

const Species: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={3} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>01 · SPECIES</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      兩種豆 · 兩種性格
    </div>

    {/* column heads */}
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 380,
        width: 1600,
        display: 'grid',
        gridTemplateColumns: '320px 1fr 1fr',
        alignItems: 'center',
        paddingBottom: 16,
        borderBottom: `1px solid ${palette.borderBright}`,
      }}
    >
      <div style={{ fontFamily: font.mono, fontSize: 20, color: palette.muted, letterSpacing: '0.2em' }}>
        ATTRIBUTE
      </div>
      <div>
        <div style={{ fontFamily: font.display, fontSize: 42, fontWeight: 800, color: palette.accent }}>
          Arabica
        </div>
        <div style={{ fontFamily: font.mono, fontSize: 18, color: palette.muted, letterSpacing: '0.18em', marginTop: 4 }}>
          高海拔 · 精品主流
        </div>
      </div>
      <div>
        <div style={{ fontFamily: font.display, fontSize: 42, fontWeight: 800, color: palette.gold }}>
          Robusta
        </div>
        <div style={{ fontFamily: font.mono, fontSize: 18, color: palette.muted, letterSpacing: '0.18em', marginTop: 4 }}>
          低海拔 · 強悍風格
        </div>
      </div>
    </div>

    {/* rows */}
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 480,
        width: 1600,
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      {speciesRows.map((row) => (
        <div
          key={row.label}
          style={{
            display: 'grid',
            gridTemplateColumns: '320px 1fr 1fr',
            alignItems: 'center',
            padding: '14px 0',
            borderBottom: `1px solid ${palette.border}`,
          }}
        >
          <div style={{ fontFamily: font.mono, fontSize: 20, color: palette.muted, letterSpacing: '0.15em' }}>
            {row.label}
          </div>
          <div style={{ fontFamily: font.body, fontSize: 28, color: palette.text }}>{row.a}</div>
          <div style={{ fontFamily: font.body, fontSize: 28, color: palette.textSoft }}>{row.r}</div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Page 4 — Roast Levels ────────────────────────────────────────────────────
const roasts = [
  { name: '淺焙', en: 'LIGHT', color: '#e8c468', note: '酸甜明亮', desc: '保留產區花香與果酸,口感清爽,body 輕。', use: '手沖 · 單品產區' },
  { name: '中淺焙', en: 'MEDIUM-LIGHT', color: '#d9a55c', note: '平衡偏酸', desc: '酸甜並陳,帶柑橘與堅果調性,辨識度高。', use: '手沖 · 虹吸' },
  { name: '中焙', en: 'MEDIUM', color: '#c47b3f', note: '平衡口感', desc: '酸、苦、甘三者均衡,適合日常飲用。', use: '手沖 · 美式 · 法式濾壓' },
  { name: '中深焙', en: 'MEDIUM-DARK', color: '#a35228', note: '厚重甘苦', desc: '焦糖與巧克力韻味浮現,body 變厚。', use: '義式 · 摩卡壺' },
  { name: '深焙', en: 'DARK', color: '#6b3018', note: '煙燻苦韻', desc: '以苦韻與煙燻為主,產區特徵幾乎消失。', use: '義式 · 牛奶咖啡 · 即溶' },
];

const Roast: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={4} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>02 · ROAST</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      從淺焙到深焙
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 322,
        fontFamily: font.body,
        fontSize: 24,
        color: palette.muted,
      }}
    >
      同一顆豆 · 烘焙度決定它的最終個性
    </div>

    {/* spectrum bar */}
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 420,
        width: 1600,
        height: 14,
        borderRadius: 7,
        background:
          'linear-gradient(90deg, #e8c468 0%, #d9a55c 20%, #c47b3f 50%, #a35228 75%, #6b3018 100%)',
        boxShadow: '0 0 30px rgba(255,107,53,0.4)',
      }}
    />

    {/* columns */}
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 480,
        width: 1600,
        display: 'grid',
        gridTemplateColumns: 'repeat(5, 1fr)',
        gap: 28,
      }}
    >
      {roasts.map((r, i) => (
        <div
          key={r.en}
          style={{
            paddingTop: 18,
            borderTop: `2px solid ${r.color}`,
            display: 'flex',
            flexDirection: 'column',
            gap: 10,
          }}
        >
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 16,
              letterSpacing: '0.18em',
              color: palette.muted,
            }}
          >
            {String(i + 1).padStart(2, '0')}
          </div>
          <div style={{ fontFamily: font.display, fontSize: 36, fontWeight: 800, color: palette.text }}>
            {r.name}
          </div>
          <div style={{ fontFamily: font.mono, fontSize: 16, color: r.color, letterSpacing: '0.15em' }}>
            {r.en}
          </div>
          <div style={{ fontFamily: font.body, fontSize: 22, color: r.color, fontWeight: 600 }}>
            {r.note}
          </div>
          <div
            style={{
              fontFamily: font.body,
              fontSize: 22,
              color: palette.textSoft,
              lineHeight: 1.5,
              minHeight: 96,
            }}
          >
            {r.desc}
          </div>
          <div
            style={{
              marginTop: 'auto',
              paddingTop: 14,
              borderTop: `1px dashed ${palette.border}`,
              fontFamily: font.body,
              fontSize: 20,
              color: palette.muted,
            }}
          >
            <span style={{ color: palette.textSoft }}>適合 </span>
            {r.use}
          </div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Page 5 — Brewing Methods ─────────────────────────────────────────────────
const brews = [
  {
    name: 'Espresso',
    sub: '義式高壓',
    time: '25 – 30 s',
    grind: '極細',
    ratio: '1 : 2',
    flavor: '濃稠 · 焦糖 · 堅果',
  },
  {
    name: 'Pour-over',
    sub: '手沖濾杯',
    time: '2:30 – 3:30',
    grind: '中細',
    ratio: '1 : 15',
    flavor: '乾淨 · 花果 · 茶感',
  },
  {
    name: 'French Press',
    sub: '法式濾壓',
    time: '4 min',
    grind: '粗',
    ratio: '1 : 15',
    flavor: '厚實 · 醇厚 · 油感',
  },
  {
    name: 'AeroPress',
    sub: '氣壓沖煮',
    time: '1 – 2 min',
    grind: '中細',
    ratio: '1 : 15',
    flavor: '乾淨 · 飽滿 · 多元',
  },
  {
    name: 'Cold Brew',
    sub: '冷萃',
    time: '12 – 18 h',
    grind: '粗',
    ratio: '1 : 8',
    flavor: '甜潤 · 低酸 · 巧克力',
  },
];

const Row = ({ k, v }: { k: string; v: string }) => (
  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
    <span
      style={{
        fontFamily: font.mono,
        fontSize: 16,
        color: palette.muted,
        letterSpacing: '0.15em',
      }}
    >
      {k}
    </span>
    <span style={{ fontFamily: font.body, fontSize: 22, color: palette.text, fontWeight: 600 }}>
      {v}
    </span>
  </div>
);

const Brewing: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={5} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>03 · BREWING</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      五種沖煮方式
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 322,
        fontFamily: font.body,
        fontSize: 24,
        color: palette.muted,
      }}
    >
      不同器具,各有自己的最佳參數帶
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 420,
        width: 1600,
        display: 'grid',
        gridTemplateColumns: 'repeat(5, 1fr)',
        gap: 24,
      }}
    >
      {brews.map((b, i) => (
        <div
          key={b.name}
          style={{
            background: palette.surface,
            border: `1px solid ${palette.borderBright}`,
            borderRadius: 14,
            padding: '26px 24px 24px',
            display: 'flex',
            flexDirection: 'column',
            gap: 12,
            height: 560,
            boxShadow: palette.shadow,
          }}
        >
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 16,
              letterSpacing: '0.2em',
              color: palette.accent,
            }}
          >
            {String(i + 1).padStart(2, '0')} / 05
          </div>
          <div style={{ fontFamily: font.display, fontSize: 36, fontWeight: 800 }}>
            {b.name}
          </div>
          <div style={{ fontFamily: font.mono, fontSize: 16, color: palette.muted, letterSpacing: '0.12em' }}>
            {b.sub}
          </div>

          <div
            style={{
              height: 1,
              background: palette.border,
              margin: '8px 0',
            }}
          />

          <Row k="時間" v={b.time} />
          <Row k="研磨" v={b.grind} />
          <Row k="粉水比" v={b.ratio} />

          <div
            style={{
              marginTop: 'auto',
              padding: '14px 16px',
              background: palette.accentDim,
              border: `1px solid ${palette.accent}33`,
              borderRadius: 10,
            }}
          >
            <div
              style={{
                fontFamily: font.mono,
                fontSize: 14,
                color: palette.accent,
                letterSpacing: '0.18em',
                marginBottom: 6,
              }}
            >
              FLAVOR
            </div>
            <div style={{ fontFamily: font.body, fontSize: 22, color: palette.text, lineHeight: 1.4 }}>
              {b.flavor}
            </div>
          </div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Page 6 — Flavor Wheel ────────────────────────────────────────────────────
const flavorSectors = [
  { label: '水果', sub: 'Fruit', tone: '#ff6b35', items: ['莓果 · 柑橘 · 熱帶果'] },
  { label: '花香', sub: 'Floral', tone: '#e8c468', items: ['茉莉 · 玫瑰 · 柑橘花'] },
  { label: '堅果', sub: 'Nutty', tone: '#c89568', items: ['杏仁 · 榛果 · 胡桃'] },
  { label: '巧克力', sub: 'Cocoa', tone: '#8a4a2a', items: ['黑巧 · 可可 · 摩卡'] },
  { label: '焦糖', sub: 'Caramel', tone: '#d98c4a', items: ['焦糖 · 蜂蜜 · 糖蜜'] },
  { label: '香料', sub: 'Spice', tone: '#5fe0c0', items: ['肉桂 · 丁香 · 黑胡椒'] },
];

const Flavor: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={6} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>04 · FLAVOR</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      風味輪 · 你會喝到什麼
    </div>

    {/* central wheel — pure CSS conic-gradient */}
    <div
      style={{
        position: 'absolute',
        left: 720,
        top: 360,
        width: 480,
        height: 480,
        borderRadius: '50%',
        background: `conic-gradient(
          #ff6b35 0deg 60deg,
          #e8c468 60deg 120deg,
          #c89568 120deg 180deg,
          #8a4a2a 180deg 240deg,
          #d98c4a 240deg 300deg,
          #5fe0c0 300deg 360deg
        )`,
        boxShadow:
          '0 0 80px rgba(255,107,53,0.35), inset 0 0 0 1px rgba(255,255,255,0.06)',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '50%',
          transform: 'translate(-50%, -50%)',
          width: 160,
          height: 160,
          borderRadius: '50%',
          background: palette.bg,
          border: `1px solid ${palette.borderBright}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          flexDirection: 'column',
          textAlign: 'center',
        }}
      >
        <div style={{ fontFamily: font.mono, fontSize: 14, color: palette.muted, letterSpacing: '0.2em' }}>
          COFFEE
        </div>
        <div style={{ fontFamily: font.display, fontSize: 26, fontWeight: 800, color: palette.text }}>
          FLAVOR
        </div>
        <div style={{ fontFamily: font.mono, fontSize: 14, color: palette.accent, letterSpacing: '0.2em' }}>
          WHEEL
        </div>
      </div>
    </div>

    {/* sector labels — positioned around the wheel */}
    {(() => {
      const cx = 720 + 240; // wheel center x
      const cy = 360 + 240; // wheel center y
      const r = 360; // label radius
      const positions = [
        { x: cx, y: cy - r }, // top
        { x: cx + r * 0.866, y: cy - r * 0.5 }, // top-right
        { x: cx + r * 0.866, y: cy + r * 0.5 }, // bottom-right
        { x: cx, y: cy + r }, // bottom
        { x: cx - r * 0.866, y: cy + r * 0.5 }, // bottom-left
        { x: cx - r * 0.866, y: cy - r * 0.5 }, // top-left
      ];
      return flavorSectors.map((s, i) => (
        <div
          key={s.label}
          style={{
            position: 'absolute',
            left: positions[i].x - 120,
            top: positions[i].y - 40,
            width: 240,
            textAlign: 'center',
          }}
        >
          <div
            style={{
              fontFamily: font.display,
              fontSize: 28,
              fontWeight: 800,
              color: s.tone,
              letterSpacing: '-0.01em',
            }}
          >
            {s.label}
          </div>
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 14,
              color: palette.muted,
              letterSpacing: '0.18em',
              marginTop: 2,
            }}
          >
            {s.sub}
          </div>
          <div
            style={{
              fontFamily: font.body,
              fontSize: 16,
              color: palette.textSoft,
              marginTop: 6,
              lineHeight: 1.4,
            }}
          >
            {s.items[0]}
          </div>
        </div>
      ));
    })()}

    {/* bottom hint */}
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 200,
        textAlign: 'center',
        fontFamily: font.body,
        fontSize: 22,
        color: palette.muted,
      }}
    >
      同一支豆在不同烘焙度下,落在不同區塊 · 風味輪是品飲的共通語言
    </div>
  </div>
);

// ─── Page 7 — Tasting Protocol ────────────────────────────────────────────────
const tasting = [
  {
    step: '看',
    en: 'LOOK',
    action: '對著光觀察色澤與油脂',
    what: '色澤深淺反映烘焙度 · 表面油脂 (crema) 透露萃取狀態',
    tip: '把杯子傾斜 15°,更容易觀察',
  },
  {
    step: '聞',
    en: 'SMELL',
    action: '湊近杯口,深吸三次',
    what: '第一次辨識主調 · 第二次抓細節 · 第三次感受整體',
    tip: '咖啡降溫時香氣會改變',
  },
  {
    step: '啜',
    en: 'SIP',
    action: '讓液體均勻佈滿口腔',
    what: '啜吸能把空氣帶入,放大風味分子的感受',
    tip: '啜越大聲,香氣越明顯',
  },
  {
    step: '嚐',
    en: 'SAVOR',
    action: '停留 3–5 秒再嚥下',
    what: '感受甜、酸、苦、鹹、醇 (body) 五個維度',
    tip: '紀錄你對每支豆的感受,建立自己的風味記憶庫',
  },
];

const Tasting: Page = () => (
  <div style={fill}>
    <Dots />
    <FooterMark />
    <PageNumber n={7} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 140 }}>
      <Eyebrow>05 · TASTING</Eyebrow>
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 200,
        fontFamily: font.display,
        fontSize: 88,
        fontWeight: 700,
        letterSpacing: '-0.025em',
      }}
    >
      怎麼喝 · 四步品飲法
    </div>
    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 322,
        fontFamily: font.body,
        fontSize: 24,
        color: palette.muted,
      }}
    >
      把一杯咖啡拆解成四個步驟,從感知開始
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 420,
        width: 1600,
        display: 'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gap: 24,
      }}
    >
      {tasting.map((t, i) => (
        <div
          key={t.step}
          style={{
            background: palette.surface,
            border: `1px solid ${palette.borderBright}`,
            borderRadius: 14,
            padding: '28px 26px',
            display: 'flex',
            flexDirection: 'column',
            gap: 14,
            height: 540,
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          {/* corner index */}
          <div
            style={{
              position: 'absolute',
              right: 22,
              top: 22,
              fontFamily: font.mono,
              fontSize: 14,
              color: palette.accent,
              letterSpacing: '0.2em',
            }}
          >
            STEP · {String(i + 1).padStart(2, '0')}
          </div>

          {/* big step number */}
          <div
            style={{
              fontFamily: font.display,
              fontSize: 120,
              fontWeight: 800,
              color: palette.accentDim,
              lineHeight: 1,
              letterSpacing: '-0.04em',
            }}
          >
            {String(i + 1).padStart(2, '0')}
          </div>

          <div style={{ fontFamily: font.display, fontSize: 44, fontWeight: 800, color: palette.text, marginTop: -10 }}>
            {t.step}
          </div>
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 16,
              color: palette.muted,
              letterSpacing: '0.22em',
            }}
          >
            {t.en}
          </div>

          <div style={{ height: 1, background: palette.border, margin: '4px 0' }} />

          <div style={{ fontFamily: font.body, fontSize: 22, color: palette.text, fontWeight: 600, lineHeight: 1.4 }}>
            {t.action}
          </div>

          <div
            style={{
              fontFamily: font.body,
              fontSize: 20,
              color: palette.textSoft,
              lineHeight: 1.55,
            }}
          >
            {t.what}
          </div>

          <div
            style={{
              marginTop: 'auto',
              padding: '12px 14px',
              background: palette.accentDim,
              borderRadius: 8,
              fontFamily: font.body,
              fontSize: 18,
              color: palette.accentSoft,
              lineHeight: 1.5,
            }}
          >
            <span style={{ fontFamily: font.mono, letterSpacing: '0.15em', color: palette.accent }}>
              TIP ·
            </span>
            <span style={{ marginLeft: 8 }}>{t.tip}</span>
          </div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Page 8 — Closing ─────────────────────────────────────────────────────────
const closingActions = [
  { n: '01', title: '找一家咖啡館', sub: '從一杯手沖開始觀察別人怎麼沖' },
  { n: '02', title: '買一包豆子', sub: '挑一支單品產區 · 看烘焙日期' },
  { n: '03', title: '自己沖一杯', sub: '記錄粉水比、時間、感受' },
];

const Closing: Page = () => (
  <div style={fill}>
    <Dots />
    {/* radial halo behind heading */}
    <div
      style={{
        position: 'absolute',
        left: '50%',
        top: '40%',
        transform: 'translate(-50%, -50%)',
        width: 1400,
        height: 900,
        borderRadius: '50%',
        background:
          'radial-gradient(circle, rgba(255,107,53,0.16) 0%, rgba(255,107,53,0) 60%)',
        pointerEvents: 'none',
      }}
    />
    <FooterMark />
    <PageNumber n={8} total={TOTAL} />

    <div style={{ position: 'absolute', left: 160, top: 200, textAlign: 'left' }}>
      <Eyebrow>END · OF · BREW</Eyebrow>
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 280,
        fontFamily: font.display,
        fontSize: 168,
        fontWeight: 800,
        lineHeight: 1.05,
        letterSpacing: '-0.03em',
        maxWidth: 1500,
      }}
    >
      你準備好
      <br />
      <span style={{ color: palette.accent }}>下一杯了嗎?</span>
    </div>

    <div
      style={{
        position: 'absolute',
        left: 160,
        top: 720,
        display: 'flex',
        gap: 28,
      }}
    >
      {closingActions.map((a) => (
        <div
          key={a.n}
          style={{
            width: 460,
            padding: '24px 28px',
            background: palette.surface,
            border: `1px solid ${palette.borderBright}`,
            borderRadius: 14,
            display: 'flex',
            flexDirection: 'column',
            gap: 8,
          }}
        >
          <div
            style={{
              fontFamily: font.mono,
              fontSize: 18,
              color: palette.accent,
              letterSpacing: '0.2em',
            }}
          >
            {a.n}
          </div>
          <div style={{ fontFamily: font.display, fontSize: 32, fontWeight: 800, color: palette.text }}>
            {a.title}
          </div>
          <div style={{ fontFamily: font.body, fontSize: 20, color: palette.textSoft, lineHeight: 1.5 }}>
            {a.sub}
          </div>
        </div>
      ))}
    </div>
  </div>
);

// ─── Exports ──────────────────────────────────────────────────────────────────
export const meta: SlideMeta = {
  title: '從豆子到杯子 · 咖啡入門指南',
  createdAt: '2026-06-24T06:42:31.311Z',
};

export default [Cover, Agenda, Species, Roast, Brewing, Flavor, Tasting, Closing] satisfies Page[];
