import React from "react";
import { useCurrentFrame } from "remotion";
import { AMBER, GREY, TEAL, WHITE, Txt as BaseTxt, prog } from "./Schematic";
import { QuietCtx } from "./diagramCtx";

const Txt: React.FC<React.ComponentProps<typeof BaseTxt>> = (p) => (React.useContext(QuietCtx) ? null : <BaseTxt {...p} />);

/**
 * Venus episode diagram layouts (spec.layout starts with "v_"), drawn inside Diagram.tsx's Frame.
 * Same look as the other diagrams: hairline teal for the subject, muted amber for the highlight, grey context,
 * Inter labels >= 36 px. Everything draws itself in. Only numbers that are in the script are labelled.
 * Anything drawn that stands in for a real object carries the Frame's "ILLUSTRATION" tag (spec.illustration).
 */

export interface VSpec {
  layout: string;
  [k: string]: unknown;
}

const s = (spec: VSpec, k: string, d = "") => (typeof spec[k] === "string" ? (spec[k] as string) : d);
const n = (spec: VSpec, k: string, d: number) => (typeof spec[k] === "number" ? (spec[k] as number) : d);
const b = (spec: VSpec, k: string) => spec[k] === true;
const TAU = Math.PI * 2;

const Circle: React.FC<{ cx: number; cy: number; r: number; p?: number; color?: string; width?: number; dash?: string; opacity?: number; fill?: string }> = ({
  cx, cy, r, p = 1, color = TEAL, width = 3, dash, opacity = 1, fill = "none",
}) => (
  <circle cx={cx} cy={cy} r={r} fill={fill} stroke={color} strokeWidth={width} opacity={opacity}
    strokeDasharray={dash ?? `${TAU * r}`} strokeDashoffset={dash ? 0 : TAU * r * (1 - p)} transform={`rotate(-90 ${cx} ${cy})`} />
);

/** Circular arrow: arc of radius r from angle a0 to a1 (radians, clockwise on screen when a1 > a0) with an arrowhead. */
const ArcArrow: React.FC<{ cx: number; cy: number; r: number; a0: number; a1: number; color?: string; width?: number; opacity?: number }> = ({
  cx, cy, r, a0, a1, color = AMBER, width = 5, opacity = 1,
}) => {
  const pt = (a: number): [number, number] => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  const [x0, y0] = pt(a0);
  const [x1, y1] = pt(a1);
  const large = Math.abs(a1 - a0) > Math.PI ? 1 : 0;
  const sweep = a1 > a0 ? 1 : 0;
  const dir = a1 > a0 ? 1 : -1;
  const tx = -Math.sin(a1) * dir, ty = Math.cos(a1) * dir; // tangent at the end
  const hx = x1 - tx * 26, hy = y1 - ty * 26;
  const nx = -ty, ny = tx;
  return (
    <g opacity={opacity}>
      <path d={`M ${x0} ${y0} A ${r} ${r} 0 ${large} ${sweep} ${x1} ${y1}`} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" />
      <path d={`M ${x1 + tx * 6} ${y1 + ty * 6} L ${hx + nx * 16} ${hy + ny * 16} L ${hx - nx * 16} ${hy - ny * 16} Z`} fill={color} />
    </g>
  );
};

const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; p: number; color?: string; width?: number; opacity?: number }> = ({
  x1, y1, x2, y2, p, color = AMBER, width = 5, opacity = 1,
}) => {
  const ex = x1 + (x2 - x1) * p, ey = y1 + (y2 - y1) * p;
  const a = Math.atan2(y2 - y1, x2 - x1);
  return (
    <g opacity={opacity * Math.min(1, p * 3)}>
      <line x1={x1} y1={y1} x2={ex} y2={ey} stroke={color} strokeWidth={width} strokeLinecap="round" />
      {p > 0.95 ? <path d={`M ${x2} ${y2} L ${x2 - 28 * Math.cos(a - 0.45)} ${y2 - 28 * Math.sin(a - 0.45)} L ${x2 - 28 * Math.cos(a + 0.45)} ${y2 - 28 * Math.sin(a + 0.45)} Z`} fill={color} /> : null}
    </g>
  );
};

// v_spin: top-down planet, a tick on its rim turning; retro = clockwise seen from the north ------------------------------
const Spin: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const retro = s(spec, "dir", "retro") === "retro";
  const slow = b(spec, "slow");
  const cx = spec.numeral ? 1240 : 960, cy = 690, R = 190;
  const dir = retro ? 1 : -1;
  const speed = slow ? Math.max(0.15, 1 - f / 110) : 1;
  const ang = -Math.PI / 2 + dir * (slow ? (f * (1 + speed)) / 2 : f) * (TAU / 170);
  const tx = cx + R * Math.cos(ang), ty = cy + R * Math.sin(ang);
  const sun = b(spec, "sunrise") ? -Math.PI / 2 + (-dir) * f * (TAU / 400) + 2.4 : null;
  const arcLen = slow ? 4.3 * (0.35 + 0.65 * speed) : 4.3;
  return (
    <>
      <Circle cx={cx} cy={cy} r={R} p={prog(f, 4, 28)} />
      <ArcArrow cx={cx} cy={cy} r={R + 46} a0={-Math.PI / 2 - dir * 1.1} a1={-Math.PI / 2 - dir * 1.1 + dir * arcLen} opacity={prog(f, 20, 20)} />
      <line x1={cx} y1={cy} x2={tx} y2={ty} stroke={AMBER} strokeWidth={5} opacity={prog(f, 16, 14)} />
      <circle cx={tx} cy={ty} r={11} fill={AMBER} opacity={prog(f, 16, 14)} />
      {sun !== null ? (
        <g opacity={prog(f, 40, 20)}>
          <circle cx={cx + (R + 110) * Math.cos(sun)} cy={cy + (R + 110) * Math.sin(sun)} r={16} fill={WHITE} />
          <Txt x={cx + (R + 150) * Math.cos(sun)} y={cy + (R + 150) * Math.sin(sun) + 12} fill={WHITE} weight={400} size={36} tracking={3}>SUN</Txt>
        </g>
      ) : null}
      {s(spec, "numeral") ? (
        <>
          <Txt x={192} y={730} fill={WHITE} weight={200} size={210} tracking={0} opacity={prog(f, 26, 22)}>{s(spec, "numeral")}</Txt>
          <line x1={192} y1={770} x2={760} y2={770} stroke={TEAL} strokeWidth={3} opacity={prog(f, 40, 20)} />
          <Txt x={192} y={830} fill={WHITE} weight={400} size={40} tracking={4} opacity={prog(f, 44, 20)}>{s(spec, "caption")}</Txt>
        </>
      ) : null}
      {s(spec, "ask") ? <Txt x={cx} y={cy + 24} anchor="middle" fill={AMBER} weight={200} size={120} tracking={4} opacity={prog(f, 60, 20)}>{s(spec, "ask")}</Txt> : null}
    </>
  );
};

// v_bars: two horizontal bars compared ----------------------------------------------------------------------------------
const Bars: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const bars = (spec.bars as { label: string; text: string; len: number; color?: string }[]) ?? [];
  const x0 = 192, W = 1000;
  return (
    <>
      <line x1={x0} y1={470} x2={x0} y2={470 + bars.length * 190 - 40} stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 16)} />
      {bars.map((bar, i) => {
        const y = 520 + i * 190;
        const c = bar.color === "amber" ? AMBER : TEAL;
        const p = prog(f, 12 + i * 26, 46);
        return (
          <g key={i}>
            <Txt x={x0 + 20} y={y - 24} fill={c} tracking={8} opacity={prog(f, 12 + i * 26, 14)}>{bar.label}</Txt>
            <rect x={x0} y={y} width={W * bar.len * p} height={46} fill={c} opacity={0.35} stroke={c} strokeWidth={3} />
            <Txt x={x0 + W * bar.len + 36} y={y + 36} fill={WHITE} weight={300} size={46} tracking={2} opacity={prog(f, 50 + i * 26, 16)}>{bar.text}</Txt>
          </g>
        );
      })}
    </>
  );
};

// v_tablet: "tablet" = rows of wedge marks in a frame; "codex" = a page grid + a rising morning star ------------------
const Tablet: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  if (s(spec, "variant") === "codex") {
    const cols = 4, rows = 3, cw = 190, ch = 130, gx = 960 - (cols * cw) / 2;
    const cells = Array.from({ length: cols * rows }, (_, i) => i);
    return (
      <>
        {cells.map((i) => {
          const cx = gx + (i % cols) * cw, cy = 570 + Math.floor(i / cols) * ch;
          const hi = i === 6;
          return <rect key={i} x={cx} y={cy} width={cw - 16} height={ch - 16} fill={hi ? AMBER : "none"} fillOpacity={0.25} stroke={hi ? AMBER : GREY} strokeWidth={hi ? 4 : 2} opacity={prog(f, 4 + i * 4, 14)} />;
        })}
        <line x1={192} y1={500} x2={1728} y2={500} stroke={GREY} strokeWidth={2} opacity={prog(f, 4, 20)} />
        {(() => {
          const t = prog(f, 20, 70);
          const x = 330 + t * 1260;
          const y = 500 - Math.sin(t * Math.PI) * 120;
          return <circle cx={x} cy={y} r={14} fill={TEAL} opacity={prog(f, 20, 10)} />;
        })()}
        <Txt x={960} y={1010} anchor="middle" fill={WHITE} weight={400} tracking={5} opacity={prog(f, 60, 16)}>MORNING STAR TABLE</Txt>
      </>
    );
  }
  const rows = 6, per = 9;
  return (
    <>
      <rect x={560} y={440} width={800} height={500} rx={24} fill="none" stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 20)} />
      {Array.from({ length: rows }, (_, r) =>
        Array.from({ length: per }, (_, c) => {
          const x = 620 + c * 80, y = 500 + r * 70;
          return <path key={`${r}-${c}`} d={`M ${x} ${y} l 14 -22 l 14 22 Z`} fill="none" stroke={(r + c) % 5 === 0 ? AMBER : TEAL} strokeWidth={3} opacity={prog(f, 12 + r * 14 + c * 2, 10)} />;
        })
      )}
      <Txt x={960} y={1010} anchor="middle" fill={AMBER} tracking={7} opacity={prog(f, 70, 16)}>{s(spec, "caption", "OMENS KEPT IN CLAY")}</Txt>
    </>
  );
};

// v_moon: planet + moon in many small stories ---------------------------------------------------------------------------
const Moon: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const mode = s(spec, "mode", "hypo");
  if (mode === "hypo") {
    const m = prog(f, 20, 24);
    return (
      <>
        <Circle cx={780} cy={700} r={200} p={prog(f, 4, 30)} />
        <Circle cx={1300} cy={580} r={56} dash="14 10" color={AMBER} opacity={m} />
        <Txt x={1300} y={700} anchor="middle" fill={AMBER} tracking={5} opacity={prog(f, 36, 16)}>HYPOTHETICAL MOON</Txt>
        <Arrow x1={1380} y1={540} x2={1640} y2={420} p={prog(f, 50, 30)} color={GREY} width={4} />
      </>
    );
  }
  if (mode === "spiral") {
    const turns = n(spec, "turns", 2);
    const cx = 1230, cy = 690;
    const pts: string[] = [];
    const total = prog(f, 8, 90);
    const steps = 120;
    let last: [number, number] = [cx + 480, cy];
    for (let i = 0; i <= steps * total; i++) {
      const t = i / steps;
      const r = 480 - 300 * t, a = t * turns * TAU;
      last = [cx + r * Math.cos(a), cy + r * Math.sin(a) * 0.62];
      pts.push(`${i === 0 ? "M" : "L"} ${last[0].toFixed(1)} ${last[1].toFixed(1)}`);
    }
    return (
      <>
        <Circle cx={cx} cy={cy} r={140} p={prog(f, 2, 26)} />
        <path d={pts.join(" ")} fill="none" stroke={TEAL} strokeWidth={3} strokeDasharray="14 10" />
        <circle cx={last[0]} cy={last[1]} r={20} fill="none" stroke={AMBER} strokeWidth={5} opacity={prog(f, 8, 10)} />
      </>
    );
  }
  if (mode === "tides") {
    const cx = 900, cy = 700;
    return (
      <>
        <Circle cx={cx} cy={cy} r={150} p={prog(f, 4, 28)} />
        <Circle cx={1480} cy={cy} r={50} dash="12 9" color={AMBER} opacity={prog(f, 14, 20)} />
        <ellipse cx={cx} cy={cy} rx={150 + 80 * prog(f, 30, 36)} ry={150} fill="none" stroke={AMBER} strokeWidth={3} strokeDasharray="10 8" opacity={prog(f, 30, 18)} />
        <Txt x={cx} y={cy + 270} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 60, 16)}>TIDAL BULGE</Txt>
      </>
    );
  }
  if (mode === "pushpull") {
    const panel = (cx: number, away: boolean, d: number) => (
      <g>
        <Circle cx={cx} cy={720} r={120} p={prog(f, d, 22)} />
        <ArcArrow cx={cx} cy={720} r={160} a0={-2.5} a1={away ? 0.4 : -1.7} opacity={prog(f, d + 10, 18)} color={TEAL} width={4} />
        <circle cx={cx + 250} cy={540} r={36} fill="none" stroke={AMBER} strokeWidth={4} strokeDasharray="10 8" opacity={prog(f, d + 16, 14)} />
        {away ? <Arrow x1={cx + 290} y1={510} x2={cx + 400} y2={440} p={prog(f, d + 30, 24)} /> : <Arrow x1={cx + 210} y1={570} x2={cx + 130} y2={640} p={prog(f, d + 30, 24)} />}
      </g>
    );
    return (
      <>
        {panel(520, true, 4)}
        <Txt x={600} y={880} anchor="middle" fill={AMBER} tracking={4} opacity={prog(f, 40, 16)}>SPIN FAST: PUSHED AWAY</Txt>
        {panel(1280, false, 60)}
        <Txt x={1360} y={880} anchor="middle" fill={AMBER} tracking={4} opacity={prog(f, 100, 16)}>SPIN SLOW: PULLED IN</Txt>
      </>
    );
  }
  if (mode === "exchange") {
    const a = f * 0.035;
    return (
      <>
        <Circle cx={620} cy={700} r={150} p={prog(f, 4, 26)} />
        <ArcArrow cx={620} cy={700} r={196} a0={-2.6} a1={0.5} color={TEAL} width={5} opacity={prog(f, 16, 18)} />
        <Txt x={620} y={900} anchor="middle" fill={TEAL} tracking={7} opacity={prog(f, 24, 16)}>THE PLANET'S SPIN</Txt>
        <ellipse cx={1300} cy={700} rx={330} ry={190} fill="none" stroke={GREY} strokeWidth={3} strokeDasharray="10 10" opacity={prog(f, 20, 20)} />
        <circle cx={1300 + 330 * Math.cos(a)} cy={700 + 190 * Math.sin(a)} r={30} fill="none" stroke={AMBER} strokeWidth={5} opacity={prog(f, 24, 14)} />
        <Txt x={1300} y={900} anchor="middle" fill={AMBER} tracking={7} opacity={prog(f, 36, 16)}>THE MOON'S ORBIT</Txt>
        <line x1={800} y1={700} x2={960} y2={700} stroke={WHITE} strokeWidth={4} opacity={prog(f, 50, 14)} />
        <path d="M 800 700 l 24 -16 v 32 Z M 960 700 l -24 -16 v 32 Z" fill={WHITE} opacity={prog(f, 50, 14)} />
      </>
    );
  }
  if (mode === "stretch") {
    const k = prog(f, 20, 60);
    return (
      <>
        <Circle cx={1620} cy={700} r={330} p={prog(f, 2, 30)} />
        <ellipse cx={980} cy={700} rx={70 + 50 * k} ry={70 - 12 * k} fill="none" stroke={AMBER} strokeWidth={4} strokeDasharray="12 8" opacity={prog(f, 10, 16)} />
        <Arrow x1={1080 + 40 * k} y1={700} x2={1330} y2={700} p={prog(f, 30, 24)} />
        <Arrow x1={880 - 40 * k} y1={700} x2={760} y2={700} p={prog(f, 40, 24)} color={GREY} />
        <Txt x={1230} y={640} anchor="middle" fill={AMBER} tracking={5} opacity={prog(f, 60, 14)}>NEAR SIDE</Txt>
        <Txt x={790} y={640} anchor="middle" fill={GREY} tracking={5} opacity={prog(f, 60, 14)}>FAR SIDE</Txt>
      </>
    );
  }
  if (mode === "roche") {
    const cx = 700, cy = 700, R = 190;
    return (
      <>
        <Circle cx={cx} cy={cy} r={R} p={prog(f, 2, 24)} />
        <Circle cx={cx} cy={cy} r={R + 18} color={GREY} width={2} opacity={prog(f, 12, 16) * 0.8} />
        <Circle cx={cx} cy={cy} r={330} dash="16 12" color={AMBER} opacity={prog(f, 24, 24)} />
        {b(spec, "ringonly") ? (
          <Txt x={cx + 360} y={cy + 6} fill={AMBER} weight={400} size={44} tracking={6} opacity={prog(f, 50, 16)}>THE LINE</Txt>
        ) : (
          <>
            <line x1={cx + R + 18} y1={cy} x2={cx + 330} y2={cy} stroke={WHITE} strokeWidth={3} opacity={prog(f, 50, 14)} />
            <Txt x={cx + 360} y={cy - 6} fill={WHITE} weight={400} size={38} tracking={2} opacity={prog(f, 54, 14)}>ABOUT 11,000 KM</Txt>
            <Txt x={cx + 360} y={cy + 40} fill={WHITE} weight={400} size={38} tracking={2} opacity={prog(f, 58, 14)}>ABOVE THE CLOUD TOPS</Txt>
            <Txt x={192} y={1010} fill={WHITE} weight={400} size={36} tracking={3} opacity={prog(f, 60, 14)}>NOT TO SCALE</Txt>
          </>
        )}
      </>
    );
  }
  if (mode === "impact") {
    const hit = 52;
    const t = Math.min(1, f / hit);
    const x = 500 + t * (1120 - 190 - 500 - 60);
    return (
      <>
        <Circle cx={1180} cy={700} r={190} p={prog(f, 2, 24)} />
        <circle cx={x} cy={560 + 120 * t} r={58} fill="none" stroke={GREY} strokeWidth={4} opacity={f < hit + 6 ? 1 : Math.max(0, 1 - (f - hit - 6) / 14)} />
        {f > hit ? (
          <>
            <ArcArrow cx={1180} cy={700} r={250} a0={-2.7} a1={-0.6} color={AMBER} opacity={prog(f, hit, 18)} />
            <line x1={1180 - 80} y1={700 - 200} x2={1180 + 80} y2={700 + 200} stroke={AMBER} strokeWidth={3} strokeDasharray="10 10" opacity={prog(f, hit + 10, 18)} />
          </>
        ) : null}
      </>
    );
  }
  if (mode === "twojobs") {
    return (
      <>
        <Circle cx={600} cy={720} r={120} p={prog(f, 4, 22)} />
        <circle cx={640} cy={720} r={0} />
        {(() => {
          const t = prog(f, 20, 50);
          return <circle cx={860 + 160 * t} cy={560 - 70 * t} r={34} fill="none" stroke={AMBER} strokeWidth={4} strokeDasharray="10 8" opacity={1 - 0.6 * t} />;
        })()}
        <Txt x={760} y={890} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 40, 16)}>LOSE THE MOON</Txt>
        <Circle cx={1400} cy={720} r={120} p={prog(f, 60, 22)} />
        <ArcArrow cx={1400} cy={720} r={170} a0={-2.4} a1={-2.4 + 4.2 - 2.6 * prog(f, 84, 40)} opacity={prog(f, 70, 16)} />
        <Txt x={1400} y={890} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 100, 16)}>SLOW THE SPIN</Txt>
      </>
    );
  }
  if (mode === "noimpact") {
    const cx = 700, cy = 640;
    return (
      <>
        <g opacity={0.5 * prog(f, 6, 18)} stroke={GREY} strokeWidth={4} fill="none">
          {Array.from({ length: 10 }, (_, i) => {
            const a = (i / 10) * TAU;
            return <line key={i} x1={cx + 40 * Math.cos(a)} y1={cy + 40 * Math.sin(a)} x2={cx + 120 * Math.cos(a)} y2={cy + 120 * Math.sin(a)} />;
          })}
        </g>
        <line x1={cx - 170} y1={cy + 150} x2={cx + 170} y2={cy - 150} stroke={AMBER} strokeWidth={6} opacity={prog(f, 26, 14)} />
        <path d="M 1000 760 C 1250 600 1450 600 1700 740" fill="none" stroke={TEAL} strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog(f, 40, 50)} strokeLinecap="round" />
        <Txt x={1350} y={840} anchor="middle" fill={TEAL} tracking={6} opacity={prog(f, 80, 16)}>A PATIENT TIDE</Txt>
      </>
    );
  }
  // fork: a planet with two possible stories
  return (
    <>
      <Circle cx={460} cy={700} r={130} p={prog(f, 4, 24)} />
      <path d="M 600 660 C 800 600 950 560 1150 540" fill="none" stroke={TEAL} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog(f, 20, 36)} />
      <path d="M 600 740 C 800 800 950 840 1150 860" fill="none" stroke={TEAL} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog(f, 40, 36)} />
      <Circle cx={1260} cy={540} r={54} dash="12 9" color={AMBER} opacity={prog(f, 54, 18)} />
      <Txt x={1360} y={556} fill={AMBER} tracking={4} opacity={prog(f, 62, 16)}>A MOON, LOST</Txt>
      <ellipse cx={1260} cy={860} rx={90} ry={34} fill="none" stroke={GREY} strokeWidth={3} strokeDasharray="12 9" opacity={prog(f, 74, 18)} />
      <Txt x={1380} y={876} fill={WHITE} weight={400} tracking={4} opacity={prog(f, 82, 16)}>NEVER A MOON</Txt>
    </>
  );
};

// v_orbit: a planet turning on its axis while it circles the Sun --------------------------------------------------------------
const OrbitLoop: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const cx = 960, cy = 690, rx = 520, ry = 250;
  const a = -Math.PI / 2 + f * 0.012;
  const px = cx + rx * Math.cos(a), py = cy + ry * Math.sin(a);
  const sp = -f * 0.05;
  return (
    <>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 24)} />
      <circle cx={cx} cy={cy} r={34} fill={AMBER} opacity={0.9 * prog(f, 4, 18)} />
      <Txt x={cx} y={cy + 90} anchor="middle" fill={WHITE} weight={400} tracking={6} opacity={prog(f, 12, 16)}>SUN</Txt>
      <circle cx={px} cy={py} r={44} fill="none" stroke={TEAL} strokeWidth={4} opacity={prog(f, 10, 16)} />
      <line x1={px} y1={py} x2={px + 44 * Math.cos(sp)} y2={py + 44 * Math.sin(sp)} stroke={AMBER} strokeWidth={5} opacity={prog(f, 14, 14)} />
      <Txt x={192} y={1010} fill={TEAL} tracking={6} opacity={prog(f, 30, 16)}>ONE TRIP AROUND THE SUN</Txt>
    </>
  );
};

// v_wiggle: a day length that wobbles over fifteen years -----------------------------------------------------------------
const Wiggle: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const p = prog(f, 6, 70);
  const pts: string[] = [];
  const N = 160;
  for (let i = 0; i <= N * p; i++) {
    const t = i / N;
    const x = 192 + t * 1536;
    const y = 660 + Math.sin(t * 26) * 36 * (0.5 + t) + Math.sin(t * 9) * 20;
    pts.push(`${i === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`);
  }
  const band = prog(f, 40, 50);
  return (
    <>
      <line x1={192} y1={860} x2={1728} y2={860} stroke={GREY} strokeWidth={3} strokeDasharray="1536" strokeDashoffset={1536 * (1 - prog(f, 2, 30))} />
      <Txt x={1728} y={930} anchor="end" fill={WHITE} weight={400} tracking={4} opacity={prog(f, 24, 16)}>15 YEARS</Txt>
      <rect x={192} y={660 - 90 * band} width={1536} height={180 * band} fill={AMBER} opacity={0.14} stroke={AMBER} strokeWidth={3} strokeDasharray="12 10" />
      <path d={pts.join(" ")} fill="none" stroke={TEAL} strokeWidth={4} strokeLinecap="round" />
      <Txt x={192} y={540} fill={AMBER} tracking={5} opacity={prog(f, 70, 16)}>DAY LENGTH: UP TO ABOUT 21 MINUTES</Txt>
    </>
  );
};

// v_atmos: a thick atmosphere trades momentum with the surface -----------------------------------------------------------
const Atmos: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const cx = 960, cy = 1400, R = 620;
  const off = (f * 2) % 160;
  const arcPt = (a: number, r: number): [number, number] => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  return (
    <>
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={TEAL} strokeWidth={4} opacity={prog(f, 2, 22)} />
      <circle cx={cx} cy={cy} r={R + 90} fill="none" stroke={TEAL} strokeWidth={50} opacity={0.12 * prog(f, 12, 20)} />
      <circle cx={cx} cy={cy} r={R + 90} fill="none" stroke={TEAL} strokeWidth={2} strokeDasharray="30 22" strokeDashoffset={-off * 2} opacity={0.6 * prog(f, 12, 20)} />
      {[-0.28, 0, 0.28].map((d, i) => {
        const a = -Math.PI / 2 + d - ((f * 0.004) % 0.25) * 0;
        const [x, y] = arcPt(a - 0.12, R + 92);
        const [x2, y2] = arcPt(a + 0.12, R + 92);
        return <Arrow key={i} x1={x} y1={y} x2={x2} y2={y2} p={prog(f, 30 + i * 10, 24)} width={6} />;
      })}
      {(() => {
        const [x, y] = arcPt(-Math.PI / 2 + 0.4, R - 30);
        const [x2, y2] = arcPt(-Math.PI / 2 + 0.28, R - 30);
        return <Arrow x1={x} y1={y} x2={x2} y2={y2} p={prog(f, 60, 20)} color={GREY} width={5} />;
      })()}
      <Txt x={960} y={600} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 70, 16)}>MOMENTUM SWAPPED</Txt>
    </>
  );
};

// v_forces: layered planet, three things push on its spin; "heat" shows the interior's tidal heating ---------------------
const Forces: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const cx = 960, cy = 590;
  const heat = s(spec, "mode") === "heat";
  const flip = prog(f, 70, 40);
  return (
    <>
      <Circle cx={cx} cy={cy} r={230} p={prog(f, 2, 26)} />
      {[160, 90, 36].map((r, i) => <Circle key={r} cx={cx} cy={cy} r={r} color={GREY} width={2} opacity={prog(f, 10 + i * 8, 16)} />)}
      {heat ? (
        <>
          {[0, 1, 2].map((i) => {
            const k = ((f + i * 28) % 84) / 84;
            return <circle key={i} cx={cx} cy={cy} r={36 + k * 194} fill="none" stroke={AMBER} strokeWidth={3} opacity={(1 - k) * 0.9 * prog(f, 20, 16)} />;
          })}
          <Txt x={cx} y={cy + 300} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 40, 16)}>HOW THE INTERIOR DISSIPATES TIDES</Txt>
        </>
      ) : (
        <>
          <Arrow x1={cx - 560} y1={cy - 150} x2={cx - 250} y2={cy - 70} p={prog(f, 24, 24)} color={TEAL} />
          <Txt x={cx - 560} y={cy - 190} fill={TEAL} weight={400} tracking={4} opacity={prog(f, 24, 16)}>ATMOSPHERE TIDES</Txt>
          <Arrow x1={cx} y1={cy + 340} x2={cx} y2={cy + 250} p={prog(f, 40, 24)} color={AMBER} />
          <Txt x={cx} y={cy + 395} anchor="middle" fill={AMBER} weight={400} tracking={4} opacity={prog(f, 40, 16)}>INTERIOR FRICTION</Txt>
          <Arrow x1={cx + 600} y1={cy - 110} x2={cx + 260} y2={cy - 40} p={prog(f, 56, 24)} color={WHITE} />
          <Txt x={cx + 600} y={cy - 150} anchor="end" fill={WHITE} weight={400} tracking={4} opacity={prog(f, 56, 16)}>THE SUN</Txt>
          <g transform={`translate(${cx} ${cy}) scale(${1 - 2 * flip} 1)`} opacity={prog(f, 66, 14)}>
            <ArcArrow cx={0} cy={0} r={100} a0={-2.4} a1={0.4} width={6} />
          </g>
        </>
      )}
    </>
  );
};

// v_grid: many starting conditions; "band" lights a narrow region ----------------------------------------------------------
const Grid: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const cols = 9, rows = 6, x0 = 520, y0 = 480, dx = 100, dy = 82;
  const band = b(spec, "band");
  return (
    <>
      <line x1={x0 - 50} y1={y0 + rows * dy - 20} x2={x0 + cols * dx - 30} y2={y0 + rows * dy - 20} stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 16)} />
      <line x1={x0 - 50} y1={y0 - 40} x2={x0 - 50} y2={y0 + rows * dy - 20} stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 16)} />
      <Txt x={x0 + (cols * dx) / 2 - 80} y={y0 + rows * dy + 50} anchor="middle" fill={GREY} tracking={6} opacity={prog(f, 10, 16)}>SPIN</Txt>
      <g transform={`translate(${x0 - 110} ${y0 + (rows * dy) / 2 - 60}) rotate(-90)`}>
        <Txt x={0} y={0} anchor="middle" fill={GREY} tracking={6} opacity={prog(f, 10, 16)}>MOON MASS</Txt>
      </g>
      {Array.from({ length: cols * rows }, (_, i) => {
        const c = i % cols, r = Math.floor(i / cols);
        const inBand = band && c >= 6 && c <= 7 && r >= 1 && r <= 3;
        const lit = prog(f, 6 + (c + r) * 3, 12);
        const dim = band ? (inBand ? 1 : 0.25) : 1;
        return <circle key={i} cx={x0 + c * dx} cy={y0 + r * dy} r={inBand ? 16 : 11} fill={inBand ? AMBER : TEAL} opacity={lit * (band ? 0.25 + 0.75 * (inBand ? prog(f, 50, 20) : 1 - 0.75 * prog(f, 50, 20)) : dim)} />;
      })}
      {band ? <rect x={x0 + 6 * dx - 40} y={y0 + dy - 38} width={2 * dx + 80} height={2 * dy + 76} fill="none" stroke={AMBER} strokeWidth={3} strokeDasharray="12 9" opacity={prog(f, 56, 18)} /> : null}
      <Txt x={x0 - 50} y={430} fill={band ? AMBER : WHITE} weight={400} tracking={5} opacity={prog(f, 40, 16)}>{s(spec, "caption")}</Txt>
    </>
  );
};

// v_dots: one filled dot beside one empty dashed dot ----------------------------------------------------------------------
const Dots: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  return (
    <>
      <circle cx={700} cy={700} r={46} fill={TEAL} opacity={prog(f, 6, 22)} />
      <Txt x={700} y={830} anchor="middle" fill={TEAL} tracking={7} opacity={prog(f, 20, 16)}>ONE TEAM</Txt>
      <Circle cx={1220} cy={700} r={46} dash="12 9" color={AMBER} opacity={prog(f, 40, 22)} />
      <Txt x={1220} y={830} anchor="middle" fill={AMBER} tracking={7} opacity={prog(f, 54, 16)}>NOT YET TESTED</Txt>
    </>
  );
};

// v_steps: preprint -> peer review -> journal (-> an open "repeated by others?" step) --------------------------------------
const Steps: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const nodes = (spec.nodes as { label: string; dashed?: boolean; color?: string }[]) ?? [];
  const reach = n(spec, "reach", nodes.length - 1);
  const gap = 1440 / Math.max(1, nodes.length - 1);
  const x = (i: number) => 240 + i * gap;
  const y = 690;
  const mx = x(0) + (x(reach) - x(0)) * prog(f, 30, 50);
  return (
    <>
      <line x1={x(0)} y1={y} x2={x(nodes.length - 1)} y2={y} stroke={GREY} strokeWidth={3} strokeDasharray="1440" strokeDashoffset={1440 * (1 - prog(f, 2, 34))} />
      {nodes.map((nd, i) => {
        const c = nd.color === "amber" ? AMBER : nd.color === "grey" ? GREY : TEAL;
        return (
          <g key={i} opacity={prog(f, 10 + i * 10, 16)}>
            <circle cx={x(i)} cy={y} r={34} fill="#05070C" stroke={c} strokeWidth={4} strokeDasharray={nd.dashed ? "10 8" : undefined} />
            <Txt x={x(i)} y={y + 100} anchor="middle" fill={nd.dashed ? GREY : c === GREY ? WHITE : c} weight={400} tracking={4} size={38}>{nd.label}</Txt>
          </g>
        );
      })}
      <circle cx={mx} cy={y} r={14} fill={AMBER} opacity={prog(f, 30, 10)} />
    </>
  );
};

// v_bracket: open questions, a narrowing range, a stretched bracket -------------------------------------------------------
const Bracket: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const mode = s(spec, "mode", "open2");
  const br = (x: number, y: number, w: number, h: number, color: string, p: number, dash?: string) => (
    <path d={`M ${x + 40} ${y} L ${x} ${y} L ${x} ${y + h} L ${x + 40} ${y + h} M ${x + w - 40} ${y} L ${x + w} ${y} L ${x + w} ${y + h} L ${x + w - 40} ${y + h}`}
      fill="none" stroke={color} strokeWidth={5} strokeDasharray={dash} opacity={p} />
  );
  if (mode === "narrow") {
    const k = prog(f, 40, 50);
    const w = 1300 - 800 * k;
    return (
      <>
        <line x1={192} y1={860} x2={1728} y2={860} stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 16)} />
        {br(960 - w / 2, 560, w, 240, k > 0.5 ? TEAL : AMBER, prog(f, 8, 20))}
        <Txt x={960} y={940} anchor="middle" fill={WHITE} weight={400} tracking={5} opacity={prog(f, 10, 16)}>POSSIBLE STORIES</Txt>
        <Txt x={960} y={690} anchor="middle" fill={TEAL} weight={200} size={120} tracking={4} opacity={prog(f, 70, 18)}>?</Txt>
      </>
    );
  }
  if (mode === "tension") {
    const k = prog(f, 20, 50);
    return (
      <>
        {br(560 - 140 * k, 560, 800 + 280 * k, 240, AMBER, prog(f, 6, 16), "12 8")}
        <Arrow x1={760} y1={680} x2={560 - 140 * k + 90} y2={680} p={prog(f, 24, 24)} color={GREY} width={4} />
        <Arrow x1={1160} y1={680} x2={1360 + 140 * k - 90} y2={680} p={prog(f, 24, 24)} color={GREY} width={4} />
        <Txt x={960} y={940} anchor="middle" fill={AMBER} tracking={7} opacity={prog(f, 60, 16)}>A TENSION</Txt>
      </>
    );
  }
  // open2: two open questions
  return (
    <>
      <Circle cx={640} cy={640} r={130} p={prog(f, 4, 24)} />
      {br(480, 560, 320, 160, AMBER, prog(f, 24, 16), "12 8")}
      <Txt x={640} y={800} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 36, 16)}>{s(spec, "left", "ORIGIN")}</Txt>
      <Txt x={640} y={680} anchor="middle" fill={AMBER} weight={200} size={120} opacity={prog(f, 36, 16)}>?</Txt>
      {br(1100, 560, 320, 160, AMBER, prog(f, 56, 16), "12 8")}
      <Txt x={1260} y={800} anchor="middle" fill={AMBER} tracking={6} opacity={prog(f, 68, 16)}>{s(spec, "right", "FLIP")}</Txt>
      <Txt x={1260} y={680} anchor="middle" fill={AMBER} weight={200} size={120} opacity={prog(f, 68, 16)}>?</Txt>
    </>
  );
};

// v_range: spin axis with a safe teal range and an amber cluster at its slow end ---------------------------------------------
const Range: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  return (
    <>
      <line x1={192} y1={760} x2={1728} y2={760} stroke={GREY} strokeWidth={3} strokeDasharray="1536" strokeDashoffset={1536 * (1 - prog(f, 2, 30))} />
      <Txt x={192} y={830} fill={GREY} tracking={6} opacity={prog(f, 20, 16)}>FAST SPIN</Txt>
      <Txt x={1728} y={830} anchor="end" fill={GREY} tracking={6} opacity={prog(f, 20, 16)}>SLOW SPIN</Txt>
      <rect x={420} y={650} width={1000 * prog(f, 18, 40)} height={70} fill={TEAL} opacity={0.22} stroke={TEAL} strokeWidth={3} />
      <Txt x={920} y={612} anchor="middle" fill={TEAL} tracking={7} opacity={prog(f, 40, 16)}>SAFE RANGE</Txt>
      {Array.from({ length: 9 }, (_, i) => {
        const x = 1250 + ((i * 37) % 160), y = 650 + ((i * 29) % 60);
        return <circle key={i} cx={x} cy={y + 8} r={9} fill={AMBER} opacity={prog(f, 60 + i * 3, 10)} />;
      })}
      <Txt x={1330} y={560} anchor="middle" fill={AMBER} tracking={5} opacity={prog(f, 80, 16)}>GIANT IMPACTS</Txt>
    </>
  );
};

// v_tube: lava tube drawings (width, comparison, cross-section, dyke alternative) -----------------------------------------
const Tube: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const mode = s(spec, "mode", "width");
  const bracket = (x1: number, x2: number, y: number, color: string, p: number) => (
    <g opacity={p}>
      <path d={`M ${x1} ${y - 24} L ${x1} ${y + 24} M ${x2} ${y - 24} L ${x2} ${y + 24} M ${x1} ${y} L ${x2} ${y}`} stroke={color} strokeWidth={5} fill="none" />
    </g>
  );
  if (mode === "width") {
    const r = 150;
    return (
      <>
        <Circle cx={960} cy={680} r={r} p={prog(f, 4, 30)} />
        {bracket(960 - r, 960 + r, 940 - 0, AMBER, prog(f, 30, 24))}
        <Txt x={960} y={1010} anchor="middle" fill={WHITE} weight={300} size={64} tracking={4} opacity={prog(f, 44, 18)}>ABOUT 1 KM WIDE</Txt>
        <Txt x={960} y={420} anchor="middle" fill={GREY} weight={400} tracking={6} opacity={prog(f, 54, 16)}>IF IT IS A LAVA TUBE</Txt>
      </>
    );
  }
  if (mode === "compare") {
    return (
      <>
        <line x1={192} y1={720} x2={1728} y2={720} stroke={GREY} strokeWidth={3} strokeDasharray="1536" strokeDashoffset={1536 * (1 - prog(f, 2, 26))} />
        {bracket(192, 262, 600, TEAL, prog(f, 14, 20))}
        <Txt x={192} y={520} fill={TEAL} weight={400} size={42} tracking={3} opacity={prog(f, 22, 16)}>UP TO ABOUT 28 M · LANZAROTE</Txt>
        <g opacity={prog(f, 44, 14)}>
          <path d="M 292 590 l 14 20 l 14 -20" stroke={GREY} strokeWidth={4} fill="none" />
        </g>
        {bracket(340, 1728 * 1.0 - 0, 840, AMBER, prog(f, 40, 36))}
        <Txt x={340} y={940} fill={AMBER} weight={400} size={42} tracking={3} opacity={prog(f, 60, 16)}>ABOUT 1 KM · THE HYPOTHESISED VENUS TUBE</Txt>
        <Txt x={1728} y={1010} anchor="end" fill={GREY} weight={400} size={30} tracking={3} opacity={prog(f, 70, 14)}>NOT TO SCALE · SOURCE: THE PAPER</Txt>
      </>
    );
  }
  const surfY = 560;
  const surface = "M 192 560 L 760 560 L 800 640 L 880 640 L 920 560 L 1728 560";
  if (mode === "dyke") {
    return (
      <>
        <path d={surface} fill="none" stroke={GREY} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog(f, 2, 24)} />
        <Circle cx={1260} cy={800} r={110} dash="10 10" color={TEAL} opacity={0.5 * prog(f, 14, 20)} />
        <rect x={1000 - 4} y={surfY + 20} width={50 * prog(f, 30, 24)} height={380} fill={AMBER} opacity={0.2} stroke={AMBER} strokeWidth={4} strokeDasharray="14 10" />
        <Txt x={960} y={1010} anchor="middle" fill={AMBER} weight={400} size={52} tracking={6} opacity={prog(f, 56, 16)}>OR A DYKE</Txt>
      </>
    );
  }
  // section: surface, collapsed pit, roof, void; only the cavity next to the pit is confirmed
  return (
    <>
      <path d={surface} fill="none" stroke={GREY} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - prog(f, 2, 24)} />
      <path d="M 880 640 C 920 760 940 820 940 840 L 1500 840" fill="none" stroke={TEAL} strokeWidth={4} opacity={prog(f, 14, 20)} />
      <ellipse cx={1180} cy={820} rx={300} ry={120} fill="none" stroke={TEAL} strokeWidth={4} strokeDasharray="14 10" opacity={prog(f, 16, 24)} />
      <ellipse cx={1180} cy={820} rx={300} ry={120} fill={AMBER} opacity={0.18 * prog(f, 40, 20)} />
      <path d="M 880 640 C 900 760 950 790 960 800" fill="none" stroke={AMBER} strokeWidth={6} opacity={prog(f, 40, 20)} />
      <Txt x={1180} y={1010} anchor="middle" fill={AMBER} weight={400} size={44} tracking={4} opacity={prog(f, 52, 16)}>ONLY THE CAVITY NEXT TO THE PIT IS CONFIRMED</Txt>
      <Txt x={860} y={520} anchor="end" fill={GREY} weight={400} tracking={5} opacity={prog(f, 30, 16)}>COLLAPSED PIT</Txt>
    </>
  );
};

// v_paper: a paper outline with a highlighted line -------------------------------------------------------------------------
const Paper: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  return (
    <>
      <rect x={700} y={420} width={520} height={560} rx={12} fill="none" stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 18)} />
      <rect x={740} y={460} width={440} height={36} fill={TEAL} opacity={0.4 * prog(f, 12, 16)} />
      {Array.from({ length: 9 }, (_, i) => (
        <line key={i} x1={740} y1={550 + i * 46} x2={740 + (i % 3 === 2 ? 300 : 440) * prog(f, 18 + i * 5, 14)} y2={550 + i * 46} stroke={i === 4 ? AMBER : GREY} strokeWidth={i === 4 ? 6 : 3} />
      ))}
      <Txt x={960} y={380} anchor="middle" fill={WHITE} weight={400} tracking={6} opacity={prog(f, 40, 16)}>{s(spec, "kicker", "NATURE COMMUNICATIONS")}</Txt>
      <Txt x={960} y={1030} anchor="middle" fill={AMBER} weight={300} size={64} tracking={4} opacity={prog(f, 54, 16)}>{s(spec, "caption", "FEBRUARY 2026")}</Txt>
    </>
  );
};

// v_radar: an orbiter's radar pulses and echo, not a camera ---------------------------------------------------------------
const Radar: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const pulse = ((f % 60) / 60);
  return (
    <>
      <path d="M 192 860 L 1728 860" stroke={GREY} strokeWidth={3} opacity={prog(f, 2, 16)} />
      <g transform="translate(960 480)" opacity={prog(f, 4, 16)} fill="none" stroke={TEAL} strokeWidth={4}>
        <rect x={-40} y={-24} width={80} height={48} />
        <line x1={-110} y1={0} x2={-40} y2={0} /><line x1={40} y1={0} x2={110} y2={0} />
      </g>
      {[-120, 0, 120].map((dx, i) => (
        <line key={i} x1={960} y1={520} x2={960 + dx * 1.6} y2={860} stroke={TEAL} strokeWidth={3} strokeDasharray="12 12" opacity={prog(f, 16, 16) * (0.4 + 0.6 * (1 - pulse))} />
      ))}
      <path d="M 700 860 Q 800 800 880 840 T 1040 800 T 1220 850" fill="none" stroke={AMBER} strokeWidth={5} opacity={prog(f, 30, 24)} />
      <g opacity={prog(f, 44, 16)}>
        <rect x={1360} y={560} width={150} height={100} rx={10} fill="none" stroke={GREY} strokeWidth={4} />
        <circle cx={1435} cy={610} r={26} fill="none" stroke={GREY} strokeWidth={4} />
        <line x1={1340} y1={680} x2={1530} y2={540} stroke={AMBER} strokeWidth={6} />
      </g>
      <Txt x={960} y={1010} anchor="middle" fill={WHITE} weight={400} size={48} tracking={5} opacity={prog(f, 54, 16)}>RADAR, NOT A PHOTOGRAPH</Txt>
    </>
  );
};

export const DiagramVenus: React.FC<{ spec: VSpec }> = ({ spec }) => {
  const L = spec.layout;
  return (
    <>
      {L === "v_spin" ? <Spin spec={spec} /> : null}
      {L === "v_bars" ? <Bars spec={spec} /> : null}
      {L === "v_tablet" ? <Tablet spec={spec} /> : null}
      {L === "v_moon" ? <Moon spec={spec} /> : null}
      {L === "v_wiggle" ? <Wiggle spec={spec} /> : null}
      {L === "v_atmos" ? <Atmos spec={spec} /> : null}
      {L === "v_forces" ? <Forces spec={spec} /> : null}
      {L === "v_grid" ? <Grid spec={spec} /> : null}
      {L === "v_dots" ? <Dots spec={spec} /> : null}
      {L === "v_steps" ? <Steps spec={spec} /> : null}
      {L === "v_bracket" ? <Bracket spec={spec} /> : null}
      {L === "v_range" ? <Range spec={spec} /> : null}
      {L === "v_tube" ? <Tube spec={spec} /> : null}
      {L === "v_orbit" ? <OrbitLoop spec={spec} /> : null}
      {L === "v_paper" ? <Paper spec={spec} /> : null}
      {L === "v_radar" ? <Radar spec={spec} /> : null}
    </>
  );
};
