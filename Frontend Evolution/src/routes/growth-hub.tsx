import { createFileRoute } from "@tanstack/react-router";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import {
  Activity,
  ArrowUpRight,
  Bell,
  Brain,
  Check,
  CheckCircle2,
  ChevronRight,
  CircleDot,
  Cpu,
  DollarSign,
  Eye,
  Flame,
  Gauge,
  Info,
  Layers,
  Lightbulb,
  MousePointerClick,
  Pause,
  Radio,
  Rocket,
  Search,
  Shield,
  Sparkles,
  Target,
  TrendingUp,
  Users,
  X,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export const Route = createFileRoute("/growth-hub")({
  head: () => ({
    meta: [
      { title: "Growth Hub — Adora" },
      {
        name: "description",
        content:
          "Mission control for your growth OS. Live AI activity, business health, priority actions and revenue intelligence in one command center.",
      },
    ],
  }),
  component: GrowthHub,
});

/* -------------------- Ambient backdrop -------------------- */
function AmbientBackdrop() {
  return (
    <div aria-hidden className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
      <div className="absolute -top-32 left-1/4 h-[520px] w-[720px] bg-[radial-gradient(ellipse_at_center,oklch(0.62_0.24_25_/_10%),transparent_70%)]" />
      <div className="absolute top-1/2 -right-24 h-[440px] w-[600px] bg-[radial-gradient(ellipse_at_center,oklch(0.55_0.22_285_/_8%),transparent_70%)]" />
      <div className="absolute -bottom-40 left-0 h-[420px] w-[600px] bg-[radial-gradient(ellipse_at_center,oklch(0.62_0.24_25_/_5%),transparent_70%)]" />
    </div>
  );
}

/* -------------------- Primitive -------------------- */
function GlassCard({
  children,
  className = "",
  glow = false,
}: {
  children: ReactNode;
  className?: string;
  glow?: boolean;
}) {
  return (
    <div
      className={`group relative flex h-full flex-col rounded-2xl border border-white/[0.08] bg-white/[0.02] backdrop-blur-xl shadow-[0_1px_0_0_rgba(255,255,255,0.04)_inset,0_20px_60px_-30px_rgba(0,0,0,0.6)] transition-all duration-300 hover:-translate-y-0.5 hover:border-white/[0.14] hover:bg-white/[0.035] ${className}`}
    >
      {glow && (
        <div
          aria-hidden
          className="pointer-events-none absolute -inset-px rounded-2xl bg-[radial-gradient(ellipse_at_top,oklch(0.62_0.24_25_/_12%),transparent_60%)] opacity-0 transition-opacity duration-300 group-hover:opacity-100"
        />
      )}
      <div className="relative flex h-full min-h-0 flex-1 flex-col">{children}</div>
    </div>
  );
}

function SectionHead({
  icon: Icon,
  title,
  subtitle,
  action,
}: {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  subtitle?: string;
  action?: ReactNode;
}) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-white/[0.06] px-6 py-4">
      <div className="flex items-start gap-3">
        <div className="mt-0.5 flex h-9 w-9 items-center justify-center rounded-xl border border-white/[0.08] bg-white/[0.03]">
          <Icon className="h-4 w-4 text-[oklch(0.82_0.14_25)]" />
        </div>
        <div>
          <div className="text-[15px] font-semibold tracking-tight text-white">{title}</div>
          {subtitle && <div className="mt-0.5 text-xs text-white/50">{subtitle}</div>}
        </div>
      </div>
      {action}
    </div>
  );
}

/* -------------------- Utilities -------------------- */
function useCountUp(target: number, duration = 900) {
  const [v, setV] = useState(0);
  const start = useRef<number | null>(null);
  useEffect(() => {
    let raf = 0;
    const step = (t: number) => {
      if (start.current === null) start.current = t;
      const p = Math.min(1, (t - start.current) / duration);
      const eased = 1 - Math.pow(1 - p, 3);
      setV(target * eased);
      if (p < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [target, duration]);
  return v;
}

function AnimatedNumber({
  value,
  prefix = "",
  suffix = "",
  decimals = 0,
  className = "",
}: {
  value: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  className?: string;
}) {
  const v = useCountUp(value);
  const formatted = v.toLocaleString(undefined, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
  return (
    <span className={`tabular-nums ${className}`}>
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
}

/* -------------------- Hero -------------------- */
function Hero() {
  return (
    <GlassCard className="overflow-hidden p-7" glow>
      <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-[oklch(0.82_0.14_25_/_45%)] to-transparent" />
      <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex-1">
          <div className="inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/[0.06] px-2.5 py-1 text-[11px] font-medium uppercase tracking-wider text-emerald-300/90">
            <span className="relative flex h-1.5 w-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400/70 opacity-75" />
              <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-emerald-400" />
            </span>
            Adora is online · learning
          </div>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">
            Good morning, Nandish.
          </h1>
          <p className="mt-2 max-w-2xl text-[15px] leading-relaxed text-white/60">
            Adora is monitoring <span className="text-white">12 campaigns</span>, detected{" "}
            <span className="text-white">4 market changes</span>, and recommends{" "}
            <span className="text-white">2 actions</span> today. Revenue is up{" "}
            <span className="text-emerald-300">+12%</span> vs. last week.
          </p>
          <div className="mt-5 flex flex-wrap gap-6">
            <div>
              <div className="text-[11px] font-medium uppercase tracking-wider text-white/40">
                Estimated opportunity
              </div>
              <div className="mt-1 text-2xl font-semibold text-white">
                +$<AnimatedNumber value={12400} />
              </div>
            </div>
            <div className="hidden h-10 w-px self-center bg-white/10 sm:block" />
            <div>
              <div className="text-[11px] font-medium uppercase tracking-wider text-white/40">
                Today's confidence
              </div>
              <div className="mt-1 flex items-baseline gap-2 text-2xl font-semibold text-white">
                <AnimatedNumber value={94} suffix="%" />
                <span className="text-xs font-normal text-emerald-300">↑ 3</span>
              </div>
            </div>
            <div className="hidden h-10 w-px self-center bg-white/10 sm:block" />
            <div>
              <div className="text-[11px] font-medium uppercase tracking-wider text-white/40">
                Decisions executed
              </div>
              <div className="mt-1 text-2xl font-semibold text-white">
                <AnimatedNumber value={27} />
              </div>
            </div>
          </div>
        </div>
        <div className="flex flex-col items-stretch gap-2 lg:items-end">
          <button className="group/btn inline-flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-gradient-to-b from-[oklch(0.72_0.22_25)] to-[oklch(0.55_0.22_25)] px-5 py-2.5 text-sm font-semibold text-white shadow-[0_10px_30px_-12px_oklch(0.62_0.24_25_/_60%)] transition-all hover:brightness-110">
            <Check className="h-4 w-4" />
            Approve today's priority
            <ArrowUpRight className="h-4 w-4 transition-transform group-hover/btn:translate-x-0.5" />
          </button>
          <button className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-5 py-2.5 text-sm text-white/80 transition hover:bg-white/[0.06]">
            <Brain className="h-4 w-4" />
            Explain reasoning
          </button>
        </div>
      </div>
    </GlassCard>
  );
}

/* -------------------- KPI Row -------------------- */
type Kpi = {
  label: string;
  value: string;
  sub: string;
  trend?: string;
  icon: React.ComponentType<{ className?: string }>;
  tone: "emerald" | "amber" | "sky" | "violet";
  ring?: number;
};

const KPIS: Kpi[] = [
  {
    label: "Business DNA",
    value: "92%",
    sub: "Complete",
    trend: "+4 this week",
    icon: Sparkles,
    tone: "violet",
    ring: 92,
  },
  {
    label: "Growth Health",
    value: "Excellent",
    sub: "Score 92",
    trend: "↑ 8%",
    icon: Gauge,
    tone: "emerald",
    ring: 92,
  },
  {
    label: "Today's Priority",
    value: "Approve",
    sub: "Google Search expansion",
    trend: "High impact",
    icon: Flame,
    tone: "amber",
  },
  {
    label: "Currently Running",
    value: "12",
    sub: "Campaigns · 48 hypotheses",
    trend: "Reasoning",
    icon: Cpu,
    tone: "sky",
  },
];

const TONE = {
  emerald: "text-emerald-300 border-emerald-400/20 bg-emerald-400/[0.06]",
  amber: "text-amber-300 border-amber-400/20 bg-amber-400/[0.06]",
  sky: "text-sky-300 border-sky-400/20 bg-sky-400/[0.06]",
  violet: "text-violet-300 border-violet-400/20 bg-violet-400/[0.06]",
};

function RingProgress({ value, tone }: { value: number; tone: Kpi["tone"] }) {
  const c = 2 * Math.PI * 22;
  const dash = (value / 100) * c;
  const color =
    tone === "emerald"
      ? "oklch(0.75 0.18 155)"
      : tone === "amber"
      ? "oklch(0.8 0.17 75)"
      : tone === "sky"
      ? "oklch(0.75 0.15 230)"
      : "oklch(0.72 0.18 295)";
  return (
    <svg className="h-14 w-14 -rotate-90" viewBox="0 0 52 52">
      <circle cx="26" cy="26" r="22" strokeWidth="4" stroke="rgba(255,255,255,0.06)" fill="none" />
      <circle
        cx="26"
        cy="26"
        r="22"
        strokeWidth="4"
        stroke={color}
        strokeLinecap="round"
        fill="none"
        strokeDasharray={`${dash} ${c}`}
        style={{ transition: "stroke-dasharray 900ms cubic-bezier(0.22,1,0.36,1)" }}
      />
    </svg>
  );
}

function KpiCard({ k }: { k: Kpi }) {
  return (
    <GlassCard className="p-5" glow>
      <div className="flex items-start justify-between">
        <div className={`inline-flex items-center gap-1.5 rounded-full border px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider ${TONE[k.tone]}`}>
          <k.icon className="h-3 w-3" />
          {k.label}
        </div>
        {k.ring !== undefined ? (
          <div className="relative">
            <RingProgress value={k.ring} tone={k.tone} />
            <span className="absolute inset-0 flex items-center justify-center text-[11px] font-semibold text-white/80">
              {k.ring}
            </span>
          </div>
        ) : (
          <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-white/[0.08] bg-white/[0.03]">
            <k.icon className="h-4 w-4 text-white/70" />
          </div>
        )}
      </div>
      <div className="mt-4 text-2xl font-semibold tracking-tight text-white">{k.value}</div>
      <div className="mt-0.5 text-sm text-white/55">{k.sub}</div>
      {k.trend && (
        <div className="mt-3 border-t border-white/[0.05] pt-2.5 text-[11px] font-medium uppercase tracking-wider text-white/45">
          {k.trend}
        </div>
      )}
    </GlassCard>
  );
}

/* -------------------- AI Activity Feed -------------------- */
type Activity = {
  time: string;
  title: string;
  detail: string;
  icon: React.ComponentType<{ className?: string }>;
  tone: Kpi["tone"];
  live?: boolean;
};

const ACTIVITY: Activity[] = [
  { time: "9:42", title: "Detected competitor price drop", detail: "Shopify · Brand-X dropped SKU-42 by 12%. Repricing model triggered.", icon: Eye, tone: "amber", live: true },
  { time: "9:38", title: "Shifted $220 to Meta Retargeting", detail: "ROAS delta +0.6 predicted. Auto-approved under $500 threshold.", icon: DollarSign, tone: "emerald" },
  { time: "9:31", title: "Generated new audience", detail: "Lookalike from top 2% LTV cohort · 480k reachable users.", icon: Users, tone: "violet" },
  { time: "9:18", title: "Paused Campaign · Awareness-04", detail: "CPA drift +38% over 48h. Cooling for review.", icon: Pause, tone: "amber" },
  { time: "9:11", title: "Updated Growth Blueprint", detail: "Weekly plan regenerated with 3 new hypotheses.", icon: Layers, tone: "sky" },
  { time: "8:55", title: "Predicted CTR increase", detail: "Creative variant B forecasted +14% CTR at 91% confidence.", icon: TrendingUp, tone: "emerald" },
  { time: "8:40", title: "Launched Search Expansion", detail: "12 new keyword clusters live across Google Ads.", icon: Rocket, tone: "sky" },
  { time: "8:22", title: "Scanned 240 competitor pages", detail: "3 pricing signals · 1 landing page change flagged.", icon: Search, tone: "violet" },
];

function ActivityFeed() {
  return (
    <GlassCard glow>
      <SectionHead
        icon={Activity}
        title="Live AI Activity"
        subtitle="Reasoning, decisions and actions — as they happen"
        action={
          <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/[0.06] px-2.5 py-1 text-[11px] font-medium text-emerald-300">
            <span className="relative flex h-1.5 w-1.5">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400/70" />
              <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-emerald-400" />
            </span>
            Streaming
          </span>
        }
      />
      <div className="relative flex-1 overflow-hidden px-6 py-5">
        <div className="pointer-events-none absolute left-[38px] top-6 bottom-6 w-px bg-gradient-to-b from-white/[0.03] via-white/[0.1] to-white/[0.03]" />
        <ol className="space-y-4">
          {ACTIVITY.map((a, i) => (
            <li key={i} className="group/item relative flex gap-4">
              <div className="relative z-10 flex flex-col items-center">
                <div className={`flex h-9 w-9 items-center justify-center rounded-xl border ${TONE[a.tone]} shadow-[0_8px_20px_-12px_rgba(0,0,0,0.5)]`}>
                  <a.icon className="h-4 w-4" />
                </div>
              </div>
              <div className="flex-1 rounded-xl border border-white/[0.05] bg-white/[0.015] px-4 py-3 transition-all group-hover/item:border-white/[0.12] group-hover/item:bg-white/[0.03]">
                <div className="flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2 text-[13px] font-medium text-white">
                    {a.title}
                    {a.live && (
                      <span className="inline-flex h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
                    )}
                  </div>
                  <div className="text-[11px] font-medium tabular-nums text-white/40">{a.time}</div>
                </div>
                <div className="mt-1 text-[12.5px] leading-relaxed text-white/55">{a.detail}</div>
              </div>
            </li>
          ))}
        </ol>
      </div>
      <div className="border-t border-white/[0.06] px-6 py-3 text-center">
        <button className="inline-flex items-center gap-1 text-xs text-white/50 hover:text-white">
          View full timeline <ChevronRight className="h-3 w-3" />
        </button>
      </div>
    </GlassCard>
  );
}

/* -------------------- Business Health -------------------- */
const HEALTH = [
  { label: "Revenue", value: 92, tone: "emerald" as const },
  { label: "Acquisition", value: 81, tone: "sky" as const },
  { label: "Retention", value: 88, tone: "violet" as const },
  { label: "Campaign Performance", value: 76, tone: "amber" as const },
  { label: "AI Confidence", value: 94, tone: "emerald" as const },
  { label: "System Health", value: 99, tone: "sky" as const },
];

function BusinessHealth() {
  return (
    <GlassCard glow>
      <SectionHead icon={Shield} title="Business Health" subtitle="Composite score across signals" />
      <div className="flex-1 space-y-4 px-6 py-5">
        {HEALTH.map((h) => {
          const bar =
            h.tone === "emerald"
              ? "from-emerald-400/60 to-emerald-300"
              : h.tone === "amber"
              ? "from-amber-400/60 to-amber-300"
              : h.tone === "sky"
              ? "from-sky-400/60 to-sky-300"
              : "from-violet-400/60 to-violet-300";
          return (
            <div key={h.label}>
              <div className="mb-1.5 flex items-center justify-between text-[12.5px]">
                <span className="text-white/70">{h.label}</span>
                <span className="font-medium tabular-nums text-white">{h.value}</span>
              </div>
              <div className="h-1.5 overflow-hidden rounded-full bg-white/[0.05]">
                <div
                  className={`h-full rounded-full bg-gradient-to-r ${bar} shadow-[0_0_16px_-2px_currentColor]`}
                  style={{ width: `${h.value}%`, transition: "width 900ms cubic-bezier(0.22,1,0.36,1)" }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </GlassCard>
  );
}

/* -------------------- Growth Overview Chart -------------------- */
const CHART = Array.from({ length: 14 }, (_, i) => ({
  d: `D${i + 1}`,
  revenue: 3200 + Math.round(Math.sin(i / 2) * 400 + i * 180 + ((i * 53) % 220)),
  visitors: 1400 + Math.round(Math.cos(i / 2) * 200 + i * 90 + ((i * 37) % 180)),
  roas: +(3.2 + Math.sin(i / 3) * 0.6 + i * 0.06).toFixed(2),
}));

function GrowthOverview() {
  const [metric, setMetric] = useState<"revenue" | "visitors" | "roas">("revenue");
  const config = {
    revenue: { color: "oklch(0.75 0.18 155)", suffix: "$", label: "Revenue" },
    visitors: { color: "oklch(0.75 0.15 230)", suffix: "", label: "Visitors" },
    roas: { color: "oklch(0.72 0.18 295)", suffix: "x", label: "ROAS" },
  }[metric];
  return (
    <GlassCard glow className="lg:col-span-2">
      <SectionHead
        icon={TrendingUp}
        title="Growth Overview"
        subtitle="Last 14 days"
        action={
          <div className="flex gap-1 rounded-lg border border-white/[0.06] bg-white/[0.02] p-0.5">
            {(["revenue", "visitors", "roas"] as const).map((m) => (
              <button
                key={m}
                onClick={() => setMetric(m)}
                className={`rounded-md px-2.5 py-1 text-[11px] font-medium capitalize transition ${
                  metric === m ? "bg-white/[0.08] text-white" : "text-white/50 hover:text-white/80"
                }`}
              >
                {m}
              </button>
            ))}
          </div>
        }
      />
      <div className="flex-1 px-4 pb-4 pt-3">
        <div className="mb-2 flex items-baseline gap-3 px-2">
          <div className="text-2xl font-semibold tracking-tight text-white">
            {metric === "revenue" && <><span>$</span><AnimatedNumber value={48210} /></>}
            {metric === "visitors" && <AnimatedNumber value={38420} />}
            {metric === "roas" && <AnimatedNumber value={5.1} decimals={1} suffix="x" />}
          </div>
          <span className="text-xs font-medium text-emerald-300">↑ 12.4%</span>
          <span className="text-[11px] text-white/40">vs previous 14d</span>
        </div>
        <div className="h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={CHART} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
              <defs>
                <linearGradient id="gh-area" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor={config.color} stopOpacity={0.35} />
                  <stop offset="100%" stopColor={config.color} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="rgba(255,255,255,0.04)" vertical={false} />
              <XAxis dataKey="d" tick={{ fill: "rgba(255,255,255,0.35)", fontSize: 10 }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fill: "rgba(255,255,255,0.35)", fontSize: 10 }} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{
                  background: "rgba(10,10,14,0.9)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: 12,
                  fontSize: 12,
                  color: "white",
                }}
                cursor={{ stroke: "rgba(255,255,255,0.12)" }}
              />
              <Area
                type="monotone"
                dataKey={metric}
                stroke={config.color}
                strokeWidth={2}
                fill="url(#gh-area)"
                animationDuration={900}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </GlassCard>
  );
}

/* -------------------- AI Recommendation -------------------- */
function Recommendation() {
  return (
    <GlassCard glow className="overflow-hidden">
      <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-[oklch(0.72_0.18_295_/_50%)] to-transparent" />
      <SectionHead
        icon={Lightbulb}
        title="Highest Opportunity"
        subtitle="Ranked #1 of 8 by projected impact"
        action={
          <span className="inline-flex items-center gap-1.5 rounded-full border border-violet-400/20 bg-violet-400/[0.06] px-2.5 py-1 text-[11px] font-medium text-violet-300">
            <Brain className="h-3 w-3" />
            94% confidence
          </span>
        }
      />
      <div className="flex-1 px-6 py-5">
        <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
          <div>
            <div className="text-[13px] font-medium uppercase tracking-wider text-white/45">
              Recommended action
            </div>
            <h3 className="mt-2 text-xl font-semibold tracking-tight text-white">
              Move <span className="text-emerald-300">$800</span> from Meta Awareness → Google
              Search
            </h3>
            <p className="mt-2 text-[13.5px] leading-relaxed text-white/60">
              Meta Awareness has plateaued (CPA drift +22%, frequency 4.8). Google Search branded
              queries surged +38% this week with high commercial intent. Reallocating projected
              spend delivers stronger ROAS within 5 days.
            </p>
            <div className="mt-4 flex flex-wrap items-center gap-2">
              <button className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-gradient-to-b from-emerald-400/90 to-emerald-500 px-3.5 py-2 text-[12.5px] font-semibold text-emerald-950 shadow-[0_10px_24px_-12px_oklch(0.75_0.18_155_/_60%)] transition hover:brightness-110">
                <Check className="h-3.5 w-3.5" /> Approve
              </button>
              <button className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.04] px-3.5 py-2 text-[12.5px] text-white/85 transition hover:bg-white/[0.08]">
                <Brain className="h-3.5 w-3.5" /> Explain
              </button>
              <button className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-white/[0.02] px-3.5 py-2 text-[12.5px] text-white/55 transition hover:bg-white/[0.05]">
                <X className="h-3.5 w-3.5" /> Dismiss
              </button>
            </div>
          </div>
          <div className="rounded-xl border border-white/[0.06] bg-white/[0.015] p-4">
            <div className="text-[11px] font-medium uppercase tracking-wider text-white/40">
              Projected in 7 days
            </div>
            <div className="mt-1 text-3xl font-semibold text-emerald-300">
              +$<AnimatedNumber value={5800} />
            </div>
            <div className="mt-4 space-y-2.5 text-[12px]">
              {[
                { l: "ROAS lift", v: "+0.9x", t: "emerald" },
                { l: "CAC drop", v: "-14%", t: "emerald" },
                { l: "Payback", v: "5 days", t: "sky" },
                { l: "Risk", v: "Low", t: "violet" },
              ].map((r) => (
                <div key={r.l} className="flex items-center justify-between">
                  <span className="text-white/55">{r.l}</span>
                  <span className="font-medium text-white">{r.v}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </GlassCard>
  );
}

/* -------------------- Business Snapshot -------------------- */
const SNAPSHOT = [
  { l: "Revenue", v: 48210, prefix: "$", delta: "+12%", spark: [3, 5, 4, 7, 8, 9, 12], tone: "emerald" as const },
  { l: "MRR", v: 32400, prefix: "$", delta: "+8.2%", spark: [4, 4, 5, 6, 7, 8, 9], tone: "emerald" as const },
  { l: "Customers", v: 321, prefix: "", delta: "+18", spark: [2, 3, 4, 4, 5, 6, 7], tone: "sky" as const },
  { l: "Conversion", v: 6.4, prefix: "", suffix: "%", decimals: 1, delta: "+0.6", spark: [3, 4, 5, 4, 6, 6, 7], tone: "violet" as const },
  { l: "ROAS", v: 5.1, prefix: "", suffix: "x", decimals: 1, delta: "+0.9", spark: [3, 4, 4, 5, 5, 6, 7], tone: "amber" as const },
  { l: "Pipeline", v: 82, prefix: "", suffix: "%", delta: "healthy", spark: [5, 6, 6, 7, 7, 8, 8], tone: "emerald" as const },
];

function Spark({ data, tone }: { data: number[]; tone: Kpi["tone"] }) {
  const d = data.map((y, x) => ({ x, y }));
  const color =
    tone === "emerald"
      ? "oklch(0.75 0.18 155)"
      : tone === "amber"
      ? "oklch(0.8 0.17 75)"
      : tone === "sky"
      ? "oklch(0.75 0.15 230)"
      : "oklch(0.72 0.18 295)";
  return (
    <div className="h-9 w-full">
      <ResponsiveContainer>
        <LineChart data={d}>
          <Line type="monotone" dataKey="y" stroke={color} strokeWidth={1.75} dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

function BusinessSnapshot() {
  return (
    <GlassCard glow>
      <SectionHead icon={Target} title="Business Snapshot" subtitle="Real-time KPIs across your stack" />
      <div className="grid flex-1 grid-cols-2 gap-px bg-white/[0.04] sm:grid-cols-3">
        {SNAPSHOT.map((s) => (
          <div key={s.l} className="bg-[oklch(0.14_0.01_260)]/60 p-4 transition hover:bg-white/[0.02]">
            <div className="flex items-center justify-between">
              <div className="text-[11px] font-medium uppercase tracking-wider text-white/45">{s.l}</div>
              <div className={`text-[10.5px] font-semibold ${s.tone === "emerald" ? "text-emerald-300" : s.tone === "amber" ? "text-amber-300" : s.tone === "sky" ? "text-sky-300" : "text-violet-300"}`}>
                {s.delta}
              </div>
            </div>
            <div className="mt-1.5 text-xl font-semibold text-white">
              <AnimatedNumber value={s.v} prefix={s.prefix} suffix={s.suffix ?? ""} decimals={s.decimals ?? 0} />
            </div>
            <div className="mt-1">
              <Spark data={s.spark} tone={s.tone} />
            </div>
          </div>
        ))}
      </div>
    </GlassCard>
  );
}

/* -------------------- Recent Timeline + Notifications -------------------- */
const TIMELINE = [
  { day: "Today", items: [
    { t: "10:12", title: "Adora launched Search Campaign", icon: Rocket, tone: "sky" as const },
    { t: "09:38", title: "Auto-shifted $220 → Meta Retargeting", icon: DollarSign, tone: "emerald" as const },
  ]},
  { day: "Yesterday", items: [
    { t: "17:04", title: "Audience 'High-LTV Lookalike' updated", icon: Users, tone: "violet" as const },
    { t: "11:20", title: "Growth Blueprint regenerated (v14)", icon: Layers, tone: "sky" as const },
  ]},
  { day: "2 days ago", items: [
    { t: "15:47", title: "Competitor pricing shift detected", icon: Eye, tone: "amber" as const },
    { t: "09:02", title: "Weekly retention report delivered", icon: CheckCircle2, tone: "emerald" as const },
  ]},
];

function RecentTimeline() {
  return (
    <GlassCard glow className="lg:col-span-2">
      <SectionHead icon={Radio} title="Recent Timeline" subtitle="Business & AI events" />
      <div className="flex-1 px-6 py-5">
        <div className="space-y-5">
          {TIMELINE.map((g) => (
            <div key={g.day}>
              <div className="mb-2 flex items-center gap-3">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-white/40">{g.day}</div>
                <div className="h-px flex-1 bg-white/[0.06]" />
              </div>
              <ul className="space-y-1.5">
                {g.items.map((it, i) => (
                  <li key={i} className="flex items-center gap-3 rounded-lg border border-transparent px-2 py-2 transition hover:border-white/[0.08] hover:bg-white/[0.02]">
                    <div className={`flex h-7 w-7 items-center justify-center rounded-lg border ${TONE[it.tone]}`}>
                      <it.icon className="h-3.5 w-3.5" />
                    </div>
                    <div className="flex-1 text-[13px] text-white/85">{it.title}</div>
                    <div className="text-[11px] tabular-nums text-white/40">{it.t}</div>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </GlassCard>
  );
}

const NOTIFS = [
  { icon: Bell, title: "Budget threshold approaching", detail: "Meta Retargeting at 82% of daily cap.", tone: "amber" as const },
  { icon: CircleDot, title: "New market signal", detail: "Search intent for 'AI ops' up 24% WoW.", tone: "sky" as const },
  { icon: MousePointerClick, title: "Creative winning", detail: "Variant B beat control by 14% CTR.", tone: "emerald" as const },
  { icon: Info, title: "Sync complete", detail: "Shopify + GA4 refreshed 2 min ago.", tone: "violet" as const },
];

function Notifications() {
  return (
    <GlassCard glow>
      <SectionHead icon={Bell} title="Notifications" subtitle="Signals worth your attention" />
      <div className="flex-1 divide-y divide-white/[0.05] px-6 py-2">
        {NOTIFS.map((n, i) => (
          <div key={i} className="group/n flex items-start gap-3 py-3">
            <div className={`mt-0.5 flex h-8 w-8 flex-none items-center justify-center rounded-lg border ${TONE[n.tone]}`}>
              <n.icon className="h-3.5 w-3.5" />
            </div>
            <div className="flex-1">
              <div className="text-[13px] font-medium text-white">{n.title}</div>
              <div className="mt-0.5 text-[12px] leading-relaxed text-white/55">{n.detail}</div>
            </div>
            <button className="text-white/30 opacity-0 transition hover:text-white group-hover/n:opacity-100">
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        ))}
      </div>
    </GlassCard>
  );
}

/* -------------------- Page -------------------- */
function GrowthHub() {
  const kpis = useMemo(() => KPIS, []);
  return (
    <MissionControlLayout title="Growth Hub">
      <div className="relative">
        <AmbientBackdrop />
        <div className="space-y-6">
          <Hero />

          <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
            {kpis.map((k) => (
              <KpiCard key={k.label} k={k} />
            ))}
          </div>

          <div className="grid gap-5 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <ActivityFeed />
            </div>
            <BusinessHealth />
          </div>

          <div className="grid gap-5 lg:grid-cols-3">
            <GrowthOverview />
            <BusinessSnapshot />
          </div>

          <Recommendation />

          <div className="grid gap-5 lg:grid-cols-3">
            <RecentTimeline />
            <Notifications />
          </div>

          <div className="flex items-center justify-between rounded-2xl border border-white/[0.06] bg-white/[0.015] px-5 py-3 text-[11px] text-white/40">
            <div className="inline-flex items-center gap-2">
              <Zap className="h-3.5 w-3.5 text-[oklch(0.82_0.14_25)]" />
              Adora Growth OS · synced 2s ago
            </div>
            <div>v1.4.2 · session a1b2c3</div>
          </div>
        </div>
      </div>
    </MissionControlLayout>
  );
}
