import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  Sparkles,
  Brain,
  Compass,
  Rocket,
  LineChart,
  Zap,
  Bell,
  Check,
  Circle,
  Activity,
  Target,
  Workflow,
  Gauge,
  ArrowUpRight,
  MoreHorizontal,


} from "lucide-react";
import { MarketingLayout } from "@/components/layouts/MarketingLayout";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";

function DiscoverIcon({ className = "h-[18px] w-[18px]" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="discover-grad" x1="4" y1="4" x2="20" y2="20" gradientUnits="userSpaceOnUse">
          <stop stopColor="oklch(0.62 0.24 25)" />
          <stop offset="1" stopColor="oklch(0.55 0.22 285)" />
        </linearGradient>
      </defs>
      <circle cx="10.5" cy="10.5" r="6.5" stroke="url(#discover-grad)" strokeWidth="1.5" />
      <path d="M15.5 15.5L20 20" stroke="url(#discover-grad)" strokeWidth="1.5" strokeLinecap="round" />
      <circle cx="10.5" cy="10.5" r="2.5" stroke="url(#discover-grad)" strokeWidth="1" opacity="0.4" />
      <path d="M18 4L19 6L21 7L19 8L18 10L17 8L15 7L17 6Z" fill="oklch(0.62 0.24 25)" opacity="0.9" />
    </svg>
  );
}

function GrowIcon({ className = "h-[18px] w-[18px]" }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="grow-grad" x1="4" y1="4" x2="20" y2="20" gradientUnits="userSpaceOnUse">
          <stop stopColor="oklch(0.62 0.24 25)" />
          <stop offset="1" stopColor="oklch(0.55 0.22 285)" />
        </linearGradient>
      </defs>
      <path d="M3 17L9 11L13 15L21 7" stroke="url(#grow-grad)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M17 7H21V11" stroke="url(#grow-grad)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx="21" cy="7" r="2.5" stroke="url(#grow-grad)" strokeWidth="1" opacity="0.4" />
    </svg>
  );
}

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Adora — The AI Growth Operating System" },
      {
        name: "description",
        content:
          "Adora is an AI operating system that studies your business, builds a growth blueprint, and runs campaigns end-to-end.",
      },
      { property: "og:title", content: "Adora — The AI Growth Operating System" },
      {
        property: "og:description",
        content: "An AI platform that plans, launches, and optimizes growth for you.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Landing,
});

function Landing() {
  return (
    <MarketingLayout>
      <Hero />
      <div className="section-seam" />
      <BusinessIntelligence />
      <div className="section-seam" />
      <GrowthStrategy />
      <div className="section-seam" />
      <PlatformRecommendations />
      <div className="section-seam" />
      <AIDecisionMaking />
      <div className="section-seam" />
      <DashboardPreview />
      <div className="section-seam" />
      <PricingCTA />
    </MarketingLayout>
  );
}

/* ---------------- Shared primitives ---------------- */

function Eyebrow({ children }: { children: React.ReactNode }) {
  return <span className="eyebrow">{children}</span>;
}

function SectionHeader({
  eyebrow,
  title,
  subtitle,
  align = "center",
}: {
  eyebrow: string;
  title: React.ReactNode;
  subtitle?: string;
  align?: "center" | "left";
}) {
  return (
    <div className={align === "center" ? "mx-auto max-w-2xl text-center" : "max-w-xl"}>
      <Eyebrow>{eyebrow}</Eyebrow>
      <h2 className="mt-6 text-[2.5rem] font-medium leading-[1.05] tracking-tight md:text-[3.25rem]">
        {title}
      </h2>
      {subtitle && (
        <p className={`mt-6 text-[17px] leading-[1.6] text-foreground/55 ${align === "center" ? "mx-auto max-w-lg" : "max-w-md"}`}>
          {subtitle}
        </p>
      )}
    </div>
  );
}

function useInView<T extends HTMLElement>(threshold = 0.3) {
  const ref = useRef<T | null>(null);
  const [seen, setSeen] = useState(false);
  useEffect(() => {
    if (!ref.current || seen) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          setSeen(true);
          io.disconnect();
        }
      },
      { threshold },
    );
    io.observe(ref.current);
    return () => io.disconnect();
  }, [seen, threshold]);
  return { ref, seen };
}

function Counter({
  to,
  suffix = "",
  prefix = "",
  decimals = 0,
}: {
  to: number;
  suffix?: string;
  prefix?: string;
  decimals?: number;
}) {
  const { ref, seen } = useInView<HTMLSpanElement>();
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!seen) return;
    const dur = 1800;
    const start = performance.now();
    let raf = 0;
    const tick = (t: number) => {
      const p = Math.min(1, (t - start) / dur);
      const eased = 1 - Math.pow(1 - p, 3);
      setN(to * eased);
      if (p < 1) raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [seen, to]);
  return (
    <span ref={ref}>
      {prefix}
      {n.toFixed(decimals)}
      {suffix}
    </span>
  );
}

function ProgressBar({ value, accent = false }: { value: number; accent?: boolean }) {
  const { ref, seen } = useInView<HTMLDivElement>(0.4);
  return (
    <div ref={ref} className="h-1 overflow-hidden rounded-full bg-white/[0.06]">
      <div
        className={
          accent
            ? "h-full rounded-full bg-gradient-to-r from-primary to-primary-glow"
            : "h-full rounded-full bg-gradient-to-r from-white/70 to-white/40"
        }
        style={{
          width: seen ? `${value}%` : "0%",
          transition: "width 1.6s cubic-bezier(0.2, 0.8, 0.2, 1)",
        }}
      />
    </div>
  );
}

/* ---------------- HERO ---------------- */

function ParticleField() {
  // deterministic pseudo-random field to avoid SSR hydration mismatch
  const particles = Array.from({ length: 26 }).map((_, i) => {
    const seed = (i * 9301 + 49297) % 233280;
    const r = seed / 233280;
    const r2 = ((i * 1103515245 + 12345) % 2147483647) / 2147483647;
    return {
      left: `${(r * 100).toFixed(2)}%`,
      top: `${(60 + r2 * 40).toFixed(2)}%`,
      dur: `${(7 + r * 8).toFixed(2)}s`,
      delay: `${(r2 * -10).toFixed(2)}s`,
      x: `${((r - 0.5) * 40).toFixed(1)}px`,
      op: (0.35 + r2 * 0.45).toFixed(2),
      i,
    };
  });
  return (
    <div aria-hidden className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
      {particles.map((p) => (
        <span
          key={p.i}
          className="particle"
          style={{
            left: p.left,
            top: p.top,
            // @ts-expect-error CSS vars
            "--p-dur": p.dur,
            "--p-delay": p.delay,
            "--p-x": p.x,
            "--p-op": p.op,
          }}
        />
      ))}
    </div>
  );
}

function DNASphere() {
  // Business DNA sphere — animated orbital neural network
  const nodes = Array.from({ length: 14 }).map((_, i) => {
    const angle = (i / 14) * Math.PI * 2;
    return { x: Math.cos(angle) * 180, y: Math.sin(angle) * 180, i };
  });
  return (
    <div className="relative mx-auto mt-20 flex h-[420px] w-full max-w-[560px] items-center justify-center animate-ambient">
      {/* soft core glow */}
      <div className="absolute h-[280px] w-[280px] rounded-full bg-[radial-gradient(circle,oklch(0.62_0.24_25_/_45%),transparent_60%)] blur-2xl" />
      <div className="absolute h-[420px] w-[420px] rounded-full bg-[radial-gradient(circle,oklch(0.55_0.22_285_/_25%),transparent_65%)] blur-3xl" />

      <svg viewBox="-240 -240 480 480" className="relative h-full w-full">
        <defs>
          <radialGradient id="core" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="oklch(1 0 0)" stopOpacity="1" />
            <stop offset="40%" stopColor="oklch(0.72 0.22 28)" stopOpacity="0.9" />
            <stop offset="100%" stopColor="oklch(0.62 0.24 25)" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="ring" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="oklch(1 0 0 / 0)" />
            <stop offset="50%" stopColor="oklch(1 0 0 / 0.5)" />
            <stop offset="100%" stopColor="oklch(1 0 0 / 0)" />
          </linearGradient>
        </defs>

        {/* Orbital rings */}
        <g className="animate-spin-slow" style={{ transformOrigin: "0 0" }}>
          <ellipse cx="0" cy="0" rx="210" ry="60" fill="none" stroke="url(#ring)" strokeWidth="0.8" />
        </g>
        <g className="animate-spin-reverse" style={{ transformOrigin: "0 0" }}>
          <ellipse cx="0" cy="0" rx="180" ry="180" fill="none" stroke="oklch(1 0 0 / 0.08)" strokeWidth="0.6" strokeDasharray="2 4" />
        </g>
        <g className="animate-spin-slow" style={{ transformOrigin: "0 0", animationDuration: "80s" }}>
          <ellipse cx="0" cy="0" rx="60" ry="210" fill="none" stroke="url(#ring)" strokeWidth="0.8" />
        </g>

        {/* Connection lines to nodes */}
        {nodes.map((n) => (
          <line
            key={`l-${n.i}`}
            x1="0"
            y1="0"
            x2={n.x}
            y2={n.y}
            stroke="oklch(1 0 0 / 0.06)"
            strokeWidth="0.6"
          />
        ))}

        {/* Nodes */}
        {nodes.map((n) => (
          <g key={`n-${n.i}`} className="animate-orbit-pulse" style={{ animationDelay: `${(n.i * 0.2) % 3}s` }}>
            <circle cx={n.x} cy={n.y} r="3" fill="oklch(0.85 0.02 250)" />
            <circle cx={n.x} cy={n.y} r="6" fill="oklch(0.62 0.24 25 / 0.35)" />
          </g>
        ))}

        {/* Core */}
        <circle cx="0" cy="0" r="70" fill="url(#core)" />
        <circle cx="0" cy="0" r="10" fill="oklch(1 0 0)" opacity="0.9" />
      </svg>

      {/* Floating chip labels */}
      <div className="animate-float absolute left-2 top-8 rounded-xl border border-white/10 bg-background/70 px-3 py-2 text-[11px] backdrop-blur-xl" style={{ animationDelay: "0.5s" }}>
        <div className="text-foreground/50">ICP signal</div>
        <div className="font-mono text-primary-glow">+0.14</div>
      </div>
      <div className="animate-float absolute right-2 top-24 rounded-xl border border-white/10 bg-background/70 px-3 py-2 text-[11px] backdrop-blur-xl" style={{ animationDelay: "1.2s" }}>
        <div className="text-foreground/50">Confidence</div>
        <div className="font-mono text-foreground/90">92%</div>
      </div>
      <div className="animate-float absolute bottom-6 left-8 rounded-xl border border-white/10 bg-background/70 px-3 py-2 text-[11px] backdrop-blur-xl">
        <div className="text-foreground/50">Reasoning</div>
        <div className="font-mono text-foreground/90">42 hypotheses</div>
      </div>
    </div>
  );
}

function Hero() {
  return (
    <section className="relative mx-auto max-w-6xl px-6 pt-32 pb-40 text-center md:pt-40">
      {/* faint radial glow anchored to hero center */}
      <div aria-hidden className="pointer-events-none absolute left-1/2 top-1/2 -z-10 h-[900px] w-[900px] -translate-x-1/2 -translate-y-1/2 rounded-full bg-[radial-gradient(circle,oklch(0.62_0.24_25_/_7%),transparent_60%)] blur-3xl" />
      {/* ambient particle field */}
      <ParticleField />

      <div className="animate-rise">
        <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3.5 py-1.5 text-xs text-foreground/75 backdrop-blur-xl">
          <span className="relative flex h-1.5 w-1.5">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary-glow opacity-60" />
            <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-primary-glow" />
          </span>
          Introducing Adora v1 · The AI Growth OS
        </span>
      </div>

      <h1 className="animate-rise mx-auto mt-8 max-w-5xl text-[3.25rem] font-medium leading-[1.02] tracking-[-0.03em] md:text-[5.5rem] lg:text-[6.25rem]" style={{ animationDelay: "0.1s" }}>
        <span className="text-gradient-soft">The operating system</span>
        <br />
        <span className="text-gradient-soft">for </span>
        <span className="italic text-gradient-accent">AI-driven growth.</span>
      </h1>

      <p className="animate-rise mx-auto mt-8 max-w-xl text-[17px] leading-[1.65] text-foreground/60 md:text-lg" style={{ animationDelay: "0.2s" }}>
        Connect Meta &amp; Google. Adora learns your business, then launches and optimizes
        your ads every day — so you focus on the business, not the dashboards.
      </p>

      <div className="animate-rise mt-10 flex flex-wrap items-center justify-center gap-3" style={{ animationDelay: "0.3s" }}>
        <Link
          to="/auth"
          className="btn-lift group inline-flex items-center gap-2 rounded-full bg-gradient-to-b from-primary-glow to-primary px-6 py-3.5 text-sm font-medium text-primary-foreground shadow-[0_0_50px_-12px_oklch(0.62_0.24_25_/_75%)] hover:brightness-110 hover:shadow-[0_0_60px_-8px_oklch(0.62_0.24_25)]"
        >
          Start free
          <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-0.5" />
        </Link>
        <Link
          to="/growth-hub"
          className="btn-lift inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.03] px-6 py-3.5 text-sm font-medium text-foreground/90 backdrop-blur-xl hover:border-white/25 hover:bg-white/[0.06]"
        >
          See the platform
        </Link>
      </div>

      {/* DNA sphere centerpiece */}
      <DNASphere />

      {/* Trusted-by strip */}
      <div className="mx-auto mt-20 max-w-2xl">
        <div className="text-[11px] uppercase tracking-[0.24em] text-foreground/35">
          Trusted by operators at
        </div>
        <div className="mt-6 flex flex-wrap items-center justify-center gap-x-10 gap-y-4 text-sm font-medium text-foreground/40">
          {["Northwind", "Meridian", "Orbital", "Halcyon", "Vantage", "Ionos"].map((b) => (
            <span key={b} className="tracking-tight transition-colors duration-300 hover:text-foreground/70">{b}</span>
          ))}
        </div>
      </div>

      {/* soft fade to next section */}
      <div aria-hidden className="pointer-events-none absolute inset-x-0 bottom-0 h-40 bg-gradient-to-b from-transparent to-background/70" />
    </section>
  );
}

/* ---------------- BUSINESS INTELLIGENCE ---------------- */
function BusinessIntelligence() {
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <div className="grid gap-16 md:grid-cols-2 md:items-center">
        <SectionHeader
          align="left"
          eyebrow="Business Intelligence"
          title={
            <>
              <span className="text-gradient-soft">Adora learns your</span>{" "}
              <span className="italic text-gradient-accent">business DNA.</span>
            </>
          }
          subtitle="It maps your positioning, ICP, competitive landscape and revenue drivers into a single living model — updated every day, ready to reason on."
        />

        <div className="md:pl-8">
          {/* Visual: DNA map */}
          <div className="card-surface relative overflow-hidden p-6">
            <div className="pointer-events-none absolute -right-16 -top-16 h-52 w-52 rounded-full bg-primary/15 blur-3xl" />
            <div className="relative">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-[11px] tracking-wide text-foreground/40">business.dna</span>
                  <span className="rounded-full border border-white/10 px-1.5 py-0.5 font-mono text-[9px] text-foreground/45">v2.4</span>
                </div>
                <span className="inline-flex items-center gap-1.5 text-[11px] text-foreground/50">
                  <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
                  Live · updated 3s ago
                </span>
              </div>
              <div className="mt-6 space-y-4">
                {[
                  { label: "Positioning", value: 92, delta: "+4" },
                  { label: "ICP clarity", value: 87, delta: "+2" },
                  { label: "Market fit", value: 74, delta: "-1" },
                  { label: "Moats", value: 63, delta: "+6" },
                ].map((row) => (
                  <div key={row.label}>
                    <div className="mb-1.5 flex items-baseline justify-between text-[12px]">
                      <span className="text-foreground/75">{row.label}</span>
                      <span className="flex items-baseline gap-2">
                        <span className={`font-mono text-[10px] ${row.delta.startsWith("+") ? "text-emerald-400/80" : "text-foreground/40"}`}>
                          {row.delta}
                        </span>
                        <span className="font-mono text-foreground/60">{row.value}%</span>
                      </span>
                    </div>
                    <ProgressBar value={row.value} />
                  </div>
                ))}
              </div>

              <div className="mt-8 grid grid-cols-3 gap-2">
                {[
                  { icon: Target, l: "ICP", v: "3 segments" },
                  { icon: Activity, l: "Signals", v: "1.2k / day" },
                  { icon: Gauge, l: "Health", v: "A" },
                ].map((c) => (
                  <div key={c.l} className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-3">
                    <div className="flex items-center justify-between">
                      <c.icon className="h-3.5 w-3.5 text-foreground/60" strokeWidth={1.5} />
                      <MoreHorizontal className="h-3 w-3 text-foreground/25" />
                    </div>
                    <div className="mt-3 text-[11px] text-foreground/50">{c.l}</div>
                    <div className="text-[13px] text-foreground/90">{c.v}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* checklist row */}
      <ul className="mt-14 grid gap-3 text-sm text-foreground/80 md:grid-cols-3">
        {[
          "Signals across product, market, and competitors",
          "Auto-derived ICP, positioning and moats",
          "Confidence-scored, always source-linked",
        ].map((l) => (
          <li key={l} className="flex items-start gap-3 rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
            <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-white/15 bg-white/[0.05]">
              <Check className="h-3 w-3 text-foreground/80" strokeWidth={2.5} />
            </div>
            <span className="text-[13px] leading-[1.55]">{l}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

/* ---------------- GROWTH STRATEGY ---------------- */
function GrowthStrategy() {
  const nodes = [
    { title: "Awareness", copy: "Top-of-funnel plays", icon: Sparkles },
    { title: "Acquisition", copy: "Channel-fit campaigns", icon: Rocket },
    { title: "Activation", copy: "Onboarding flows", icon: Zap },
    { title: "Retention", copy: "Lifecycle programs", icon: LineChart },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <SectionHeader
        eyebrow="Growth Strategy"
        title={
          <>
            <span className="text-gradient-soft">A blueprint that reasons —</span>{" "}
            <span className="italic text-foreground/70">not a template.</span>
          </>
        }
        subtitle="Adora composes a full-funnel strategy tuned to your stage, budget and goals — with every recommendation explained."
      />

      <div className="mt-20">
        <div className="relative grid gap-4 md:grid-cols-4">
          <div className="pointer-events-none absolute inset-x-0 top-1/2 -z-0 hidden h-px -translate-y-1/2 bg-gradient-to-r from-transparent via-white/15 to-transparent md:block" />
          {nodes.map((n, i) => (
            <div key={n.title} className="card-surface relative p-6">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-white/10 bg-white/[0.03]">
                  <n.icon className="h-4 w-4 text-foreground/75" strokeWidth={1.5} />
                </div>
                <span className="font-mono text-[10px] tracking-wider text-foreground/35">STEP 0{i + 1}</span>
              </div>
              <h4 className="mt-6 text-base font-medium">{n.title}</h4>
              <p className="mt-1 text-[12px] leading-[1.55] text-foreground/55">{n.copy}</p>
            </div>
          ))}
        </div>

        <div className="card-surface mt-6 flex flex-wrap items-center justify-between gap-4 p-5">
          <div className="flex items-center gap-3">
            <Workflow className="h-4 w-4 text-foreground/70" strokeWidth={1.5} />
            <span className="text-[13px] text-foreground/75">
              Every step ships with owners, KPIs and a live confidence score.
            </span>
          </div>
          <Link
            to="/blueprint"
            className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/[0.03] px-4 py-2 text-xs font-medium text-foreground/85 transition hover:bg-white/[0.08]"
          >
            View a sample blueprint <ArrowUpRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>
    </section>
  );
}

/* ---------------- PLATFORM RECOMMENDATIONS ---------------- */



function PlatformRecommendations() {
  const platforms = [
    {
      name: "Meta Ads",
      handle: "meta · fb + instagram",
      fit: 94,
      roas: "4.8×",
      spend: "$18.4k",
      delta: "+22%",
      accent: true,
      Logo: MetaLogo,
      spark: [12, 18, 15, 22, 26, 24, 32, 30, 38, 42, 46, 52],
      note: "Highest-fit channel · re-ranked #1",
    },
    {
      name: "Google Ads",
      handle: "google · search + pmax",
      fit: 88,
      roas: "3.9×",
      spend: "$12.1k",
      delta: "+14%",
      accent: false,
      Logo: GoogleLogo,
      spark: [20, 22, 21, 24, 26, 25, 28, 30, 29, 33, 35, 38],
      note: "Compounding branded demand",
    },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <div className="grid gap-16 md:grid-cols-2 md:items-center">
        <div className="card-surface relative order-2 overflow-hidden p-6 md:order-1">
          <div className="pointer-events-none absolute -left-16 -top-16 h-52 w-52 rounded-full bg-primary/15 blur-3xl" />
          <div className="pointer-events-none absolute -right-20 -bottom-20 h-56 w-56 rounded-full bg-[oklch(0.55_0.22_260_/_18%)] blur-3xl" />
          <div className="relative">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] tracking-wide text-foreground/40">recommendations.rank</span>
              <span className="rounded-full border border-white/10 bg-white/[0.03] px-2 py-0.5 text-[10px] text-foreground/60">
                2 primary channels · reranked 2h ago
              </span>
            </div>
            <div className="mt-6 space-y-4">
              {platforms.map((p, i) => {
                const max = Math.max(...p.spark);
                const min = Math.min(...p.spark);
                const points = p.spark
                  .map((v, idx) => {
                    const x = (idx / (p.spark.length - 1)) * 100;
                    const y = 100 - ((v - min) / (max - min || 1)) * 90 - 5;
                    return `${x},${y}`;
                  })
                  .join(" ");
                return (
                  <div
                    key={p.name}
                    className="group relative overflow-hidden rounded-2xl border border-white/[0.06] bg-gradient-to-b from-white/[0.035] to-white/[0.01] p-5 transition hover:border-white/20 hover:from-white/[0.055]"
                  >
                    <div
                      aria-hidden
                      className={`pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent to-transparent ${
                        p.accent ? "via-primary/60" : "via-white/25"
                      }`}
                    />
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex items-center gap-3.5">
                        <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-white/10 bg-white/[0.04] shadow-[0_10px_30px_-12px_rgba(0,0,0,0.6)]">
                          <p.Logo className="h-6 w-6" />
                        </div>
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="font-mono text-[10px] text-foreground/35">
                              {String(i + 1).padStart(2, "0")}
                            </span>
                            <div className="text-[15px] font-medium text-foreground/95">{p.name}</div>
                            {p.accent && (
                              <span className="rounded-full border border-primary/30 bg-primary/10 px-1.5 py-0.5 text-[9px] font-medium uppercase tracking-wider text-primary-glow">
                                Top pick
                              </span>
                            )}
                          </div>
                          <div className="mt-0.5 font-mono text-[10.5px] text-foreground/40">{p.handle}</div>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="font-mono text-[10px] uppercase tracking-wider text-foreground/40">Fit</div>
                        <div className="mt-0.5 flex items-baseline justify-end gap-1">
                          <span className="text-xl font-semibold tabular-nums text-foreground">{p.fit}</span>
                          <span className="text-[11px] text-foreground/45">%</span>
                        </div>
                      </div>
                    </div>

                    <div className="mt-4 grid grid-cols-3 gap-3">
                      {[
                        { l: "ROAS", v: p.roas },
                        { l: "Spend / wk", v: p.spend },
                        { l: "vs last wk", v: p.delta, positive: true },
                      ].map((m) => (
                        <div key={m.l} className="rounded-lg border border-white/[0.05] bg-black/20 px-2.5 py-2">
                          <div className="font-mono text-[9.5px] uppercase tracking-wider text-foreground/40">{m.l}</div>
                          <div
                            className={`mt-0.5 font-mono text-[12.5px] tabular-nums ${
                              m.positive ? "text-emerald-300/90" : "text-foreground/90"
                            }`}
                          >
                            {m.v}
                          </div>
                        </div>
                      ))}
                    </div>

                    <div className="mt-3.5 flex items-end gap-3">
                      <ProgressBar value={p.fit} accent={p.accent} />
                      <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="h-8 w-24 shrink-0">
                        <defs>
                          <linearGradient id={`spark-${i}`} x1="0" y1="0" x2="0" y2="1">
                            <stop
                              offset="0%"
                              stopColor={p.accent ? "oklch(0.72 0.22 25)" : "oklch(0.75 0.15 240)"}
                              stopOpacity="0.35"
                            />
                            <stop
                              offset="100%"
                              stopColor={p.accent ? "oklch(0.72 0.22 25)" : "oklch(0.75 0.15 240)"}
                              stopOpacity="0"
                            />
                          </linearGradient>
                        </defs>
                        <polygon
                          points={`0,100 ${points} 100,100`}
                          fill={`url(#spark-${i})`}
                        />
                        <polyline
                          points={points}
                          fill="none"
                          stroke={p.accent ? "oklch(0.78 0.22 25)" : "oklch(0.8 0.15 240)"}
                          strokeWidth="1.5"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          vectorEffect="non-scaling-stroke"
                        />
                      </svg>
                    </div>

                    <div className="mt-3 flex items-center justify-between border-t border-white/[0.05] pt-3 text-[11px] text-foreground/50">
                      <span className="inline-flex items-center gap-1.5">
                        <span
                          className={`h-1.5 w-1.5 rounded-full ${
                            p.accent ? "bg-primary-glow" : "bg-sky-400"
                          } animate-pulse`}
                        />
                        {p.note}
                      </span>
                      <span className="font-mono text-[10px] text-foreground/40">auto-optimising</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>


        <div className="order-1 md:order-2 md:pl-8">
          <SectionHeader
            align="left"
            eyebrow="Platform Recommendations"
            title={
              <>
                <span className="text-gradient-soft">The right channels,</span>{" "}
                <span className="italic text-foreground/70">ranked by fit.</span>
              </>
            }
            subtitle="Adora scores every channel against your ICP, budget and stage — so you invest where the math actually wins."
          />
          <ul className="mt-8 space-y-3 text-sm text-foreground/80">
            {[
              "Fit-scored across paid, organic and lifecycle",
              "Budget allocation modeled from projected ROAS",
              "Reranks weekly as new data arrives",
            ].map((l) => (
              <li key={l} className="flex items-start gap-3">
                <div className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-white/15 bg-white/[0.05]">
                  <Check className="h-3 w-3 text-foreground/80" strokeWidth={2.5} />
                </div>
                <span className="text-[13px] leading-[1.55]">{l}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

/* ---------------- AI DECISION MAKING ---------------- */
function AIDecisionMaking() {
  const steps = [
    { t: "0.2s", label: "Ingesting signals", detail: "Analytics · CRM · Ads · Market" },
    { t: "0.8s", label: "Reasoning", detail: "Weighing 42 hypotheses" },
    { t: "1.4s", label: "Recommending", detail: "3 strategies · confidence 91%" },
    { t: "2.1s", label: "Executing", detail: "Campaign scheduled to launch" },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <SectionHeader
        eyebrow="AI Decision Making"
        title={
          <>
            <span className="text-gradient-soft">Every decision, with</span>{" "}
            <span className="italic text-foreground/70">a paper trail.</span>
          </>
        }
        subtitle="Watch Adora think. Every recommendation shows the signals, weights and reasoning behind it — you stay in control."
      />

      <div className="card-surface mx-auto mt-16 max-w-3xl overflow-hidden p-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="font-mono text-[11px] tracking-wide text-foreground/40">adora.reasoning</span>
            <span className="rounded-full border border-white/10 px-1.5 py-0.5 font-mono text-[9px] text-foreground/45">trace #48219</span>
          </div>
          <span className="inline-flex items-center gap-1.5 text-[11px] text-foreground/50">
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-primary-glow" />
            Thinking · 2.1s elapsed
          </span>
        </div>
        <ol className="relative mt-8 space-y-6 border-l border-white/10 pl-6">
          {steps.map((s, i) => (
            <li key={s.label} className="relative">
              <span className="absolute -left-[29px] top-1 flex h-4 w-4 items-center justify-center rounded-full bg-background ring-2 ring-white/25">
                <Circle className="h-1.5 w-1.5 fill-foreground/70 text-foreground/70" />
              </span>
              <div className="flex items-baseline justify-between">
                <span className="text-[13px] font-medium text-foreground/90">{s.label}</span>
                <span className="font-mono text-[11px] text-foreground/40">{s.t}</span>
              </div>
              <p className="mt-1 text-[12px] text-foreground/55">{s.detail}</p>
              {i < steps.length - 1 && (
                <div className="mt-4 h-px bg-gradient-to-r from-white/10 to-transparent" />
              )}
            </li>
          ))}
        </ol>

        <div className="mt-8 overflow-hidden rounded-2xl border border-primary/25 bg-gradient-to-b from-primary/[0.08] to-transparent p-5">
          <div className="flex items-center justify-between text-[11px]">
            <span className="uppercase tracking-[0.16em] text-foreground/50">Recommended action</span>
            <span className="font-mono text-primary-glow">confidence 91%</span>
          </div>
          <div className="mt-2 text-[15px] font-medium leading-[1.5]">
            Launch LinkedIn ABM sequence targeting Series-B SaaS founders in EMEA.
          </div>
          <div className="mt-4 flex flex-wrap gap-2 text-[10px] font-mono text-foreground/50">
            {["+$142k projected", "ROAS 3.8×", "6 wk cycle", "auto-optimizes"].map((tag) => (
              <span key={tag} className="rounded-full border border-white/10 bg-white/[0.03] px-2 py-1">{tag}</span>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

/* ---------------- DASHBOARD PREVIEW ---------------- */
function DashboardPreview() {
  const activities = [
    { u: "AR", who: "Aria",  what: "approved EMEA ABM launch",  t: "2m" },
    { u: "AD", who: "Adora", what: "reranked 6 platforms",       t: "18m" },
    { u: "JM", who: "Jonas", what: "adjusted Q4 budget to $84k", t: "1h" },
    { u: "AD", who: "Adora", what: "detected competitor pricing", t: "3h" },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <SectionHeader
        eyebrow="Mission Control"
        title={
          <>
            <span className="text-gradient-soft">Your growth engine —</span>{" "}
            <span className="italic text-foreground/70">in one glass surface.</span>
          </>
        }
        subtitle="A calm, opinionated workspace built for operators. Everything Adora sees, thinks and ships — right where you work."
      />

      <div className="card-surface relative mt-16 overflow-hidden p-2 md:p-2.5">
        <div className="pointer-events-none absolute -left-32 -top-32 h-96 w-96 rounded-full bg-primary/[0.12] blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 -right-32 h-96 w-96 rounded-full bg-[oklch(0.55_0.22_285_/_18%)] blur-3xl" />

        {/* Window chrome */}
        <div className="relative rounded-2xl border border-white/10 bg-background/70 backdrop-blur-xl">
          <div className="flex items-center gap-3 border-b border-white/[0.06] px-4 py-2.5">
            <div className="flex gap-1.5">
              <span className="h-2.5 w-2.5 rounded-full bg-white/15" />
              <span className="h-2.5 w-2.5 rounded-full bg-white/15" />
              <span className="h-2.5 w-2.5 rounded-full bg-white/15" />
            </div>
            <div className="mx-auto rounded-md border border-white/10 bg-white/[0.03] px-3 py-0.5 font-mono text-[10px] text-foreground/50">
              adora.app / workspace / overview
            </div>
            <div className="w-12" />
          </div>

          <div className="grid gap-2 p-2 md:grid-cols-[220px_1fr_260px] md:p-3">
            {/* Sidebar */}
            <aside className="rounded-xl border border-white/[0.06] bg-white/[0.015] p-3">
              <div className="flex items-center gap-2 pb-4">
                <div className="h-6 w-6 rounded-md bg-gradient-to-br from-primary-glow to-primary shadow-[0_0_20px_-4px_oklch(0.62_0.24_25_/_60%)]" />
                <span className="text-[13px] font-medium">Adora</span>
                <span className="ml-auto rounded border border-white/10 px-1 py-0.5 font-mono text-[9px] text-foreground/40">⌘K</span>
              </div>
              <nav className="space-y-0.5 text-[13px]">
                {[
                  { l: "Overview", active: true, n: null },
                  { l: "Business", n: null },
                  { l: "Blueprint", n: "3" },
                  { l: "Campaigns", n: "12" },
                  { l: "Insights", n: null },
                  { l: "Settings", n: null },
                ].map((i) => (
                  <div
                    key={i.l}
                    className={`flex items-center gap-2 rounded-md px-2.5 py-1.5 ${
                      i.active
                        ? "bg-white/[0.06] text-foreground"
                        : "text-foreground/55 hover:bg-white/[0.03]"
                    }`}
                  >
                    <span className={`h-1 w-1 rounded-full ${i.active ? "bg-primary-glow" : "bg-foreground/25"}`} />
                    {i.l}
                    {i.n && <span className="ml-auto font-mono text-[10px] text-foreground/40">{i.n}</span>}
                  </div>
                ))}
              </nav>
              <div className="mt-6 rounded-lg border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="flex items-center gap-2">
                  <div className="h-6 w-6 rounded-full bg-gradient-to-br from-primary/60 to-primary-glow/60 text-[10px] flex items-center justify-center font-medium">AR</div>
                  <div className="min-w-0">
                    <div className="truncate text-[11px] text-foreground/80">Aria Reyes</div>
                    <div className="truncate text-[10px] text-foreground/45">Pro · Northwind</div>
                  </div>
                </div>
              </div>
            </aside>

            {/* Main */}
            <section className="space-y-2">
              <div className="grid grid-cols-3 gap-2">
                {[
                  { l: "MRR", v: "$48,240", d: "+12.4%", up: true },
                  { l: "Pipeline", v: "$212k", d: "+8.1%", up: true },
                  { l: "ROAS", v: "4.7×", d: "+0.6", up: true },
                ].map((k) => (
                  <div key={k.l} className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-3.5">
                    <div className="flex items-center justify-between">
                      <div className="text-[11px] text-foreground/50">{k.l}</div>
                      <span className="font-mono text-[9px] text-foreground/35">30d</span>
                    </div>
                    <div className="mt-2 text-[22px] font-medium tracking-tight text-gradient-soft">{k.v}</div>
                    <div className={`mt-0.5 flex items-center gap-1 text-[11px] ${k.up ? "text-emerald-400/85" : "text-foreground/50"}`}>
                      <ArrowUpRight className="h-3 w-3" strokeWidth={2} />
                      {k.d}
                    </div>
                  </div>
                ))}
              </div>

              {/* Chart */}
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-[12px] font-medium text-foreground/85">Revenue</div>
                    <div className="text-[10px] text-foreground/40">Last 30 days · updated 12:04 UTC</div>
                  </div>
                  <div className="flex gap-1 rounded-md border border-white/10 p-0.5 text-[10px]">
                    {["7d", "30d", "90d"].map((t, i) => (
                      <span key={t} className={`rounded px-1.5 py-0.5 ${i === 1 ? "bg-white/10 text-foreground/90" : "text-foreground/45"}`}>{t}</span>
                    ))}
                  </div>
                </div>
                <svg viewBox="0 0 400 140" className="mt-3 h-32 w-full">
                  <defs>
                    <linearGradient id="chart-g2" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="oklch(0.72 0.22 28 / 0.35)" />
                      <stop offset="100%" stopColor="oklch(0.72 0.22 28 / 0)" />
                    </linearGradient>
                  </defs>
                  {/* grid */}
                  {[0, 1, 2, 3].map((i) => (
                    <line key={i} x1="0" y1={20 + i * 30} x2="400" y2={20 + i * 30} stroke="oklch(1 0 0 / 0.04)" strokeWidth="0.5" />
                  ))}
                  <path
                    d="M0 100 L40 88 L80 92 L120 70 L160 76 L200 58 L240 64 L280 42 L320 50 L360 32 L400 38 L400 140 L0 140 Z"
                    fill="url(#chart-g2)"
                  />
                  <path
                    className="animate-draw"
                    style={{ ["--dash" as string]: "1000" }}
                    d="M0 100 L40 88 L80 92 L120 70 L160 76 L200 58 L240 64 L280 42 L320 50 L360 32 L400 38"
                    fill="none"
                    stroke="oklch(0.85 0.15 30)"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                  <circle cx="360" cy="32" r="3" fill="oklch(0.85 0.15 30)" />
                  <circle cx="360" cy="32" r="6" fill="oklch(0.85 0.15 30 / 0.25)" />
                </svg>
                <div className="mt-2 flex justify-between font-mono text-[9px] text-foreground/35">
                  {["Jun 1", "Jun 8", "Jun 15", "Jun 22", "Jun 30"].map((d) => <span key={d}>{d}</span>)}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
                  <div className="flex items-center justify-between">
                    <div className="text-[11px] text-foreground/50">Active campaigns</div>
                    <span className="font-mono text-[10px] text-foreground/40">3 live</span>
                  </div>
                  <div className="mt-3 space-y-2">
                    {[
                      { c: "EMEA ABM · LinkedIn", s: "live" },
                      { c: "Search · Brand", s: "live" },
                      { c: "Lifecycle · Winback", s: "live" },
                    ].map((c) => (
                      <div key={c.c} className="flex items-center justify-between text-[11px]">
                        <span className="flex items-center gap-2 text-foreground/80 min-w-0 truncate">
                          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_8px_oklch(0.7_0.2_150)]" />
                          {c.c}
                        </span>
                        <span className="font-mono text-[10px] text-foreground/45">{c.s}</span>
                      </div>
                    ))}
                  </div>
                </div>
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
                  <div className="text-[11px] text-foreground/50">Blueprint progress</div>
                  <div className="mt-3 flex items-center gap-4">
                    <div className="relative h-14 w-14">
                      <svg viewBox="0 0 36 36" className="h-14 w-14 -rotate-90">
                        <circle cx="18" cy="18" r="15.9" stroke="oklch(1 0 0 / 6%)" strokeWidth="3" fill="none" />
                        <circle
                          cx="18"
                          cy="18"
                          r="15.9"
                          stroke="oklch(0.85 0.15 30)"
                          strokeWidth="3"
                          strokeDasharray="72 100"
                          strokeLinecap="round"
                          fill="none"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center text-[12px] font-medium">72%</div>
                    </div>
                    <div className="text-[11px] text-foreground/60">
                      9 of 12 milestones<br />
                      <span className="font-mono text-[10px] text-foreground/40">ETA Aug 24</span>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            {/* AI Panel */}
            <aside className="rounded-xl border border-white/[0.06] bg-white/[0.02] p-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-[13px]">
                  <Sparkles className="h-3.5 w-3.5 text-primary-glow" strokeWidth={1.5} />
                  <span className="font-medium">Adora</span>
                  <span className="font-mono text-[9px] text-foreground/40">v1.4</span>
                </div>
                <div className="relative">
                  <Bell className="h-3.5 w-3.5 text-foreground/50" strokeWidth={1.5} />
                  <span className="absolute -right-0.5 -top-0.5 h-1.5 w-1.5 rounded-full bg-primary" />
                </div>
              </div>
              <div className="mt-4 space-y-2 text-[11px]">
                <div className="rounded-lg border border-primary/25 bg-gradient-to-b from-primary/[0.1] to-transparent p-2.5">
                  <div className="flex items-center justify-between">
                    <div className="text-primary-glow text-[10px] uppercase tracking-wider">New recommendation</div>
                    <span className="font-mono text-[9px] text-foreground/40">just now</span>
                  </div>
                  <div className="mt-1 text-foreground/85 leading-[1.5]">
                    Shift 18% of paid budget to LinkedIn ABM this week.
                  </div>
                </div>
                {activities.map((a) => (
                  <div key={a.what} className="flex items-start gap-2 rounded-lg border border-white/[0.05] bg-white/[0.015] p-2.5">
                    <div className={`h-5 w-5 shrink-0 rounded-full text-[9px] flex items-center justify-center font-medium ${a.u === "AD" ? "bg-gradient-to-br from-primary to-primary-glow" : "bg-white/10 text-foreground/80"}`}>
                      {a.u}
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="text-foreground/80 leading-[1.4]">
                        <span className="font-medium">{a.who}</span> <span className="text-foreground/55">{a.what}</span>
                      </div>
                      <div className="font-mono text-[9px] text-foreground/35">{a.t} ago</div>
                    </div>
                  </div>
                ))}
              </div>
            </aside>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ---------------- PRICING / CTA ---------------- */
type PricingPlan = {
  name: string;
  price: string;
  tag: string;
  badge?: string;
  features: string[];
  cta: string;
  helper?: string;
  highlight: boolean;
};

function PricingGrid({ plans }: { plans: PricingPlan[] }) {
  const defaultIndex = plans.findIndex((p) => p.highlight);
  const [hovered, setHovered] = useState<number | null>(null);
  const activeIndex = hovered ?? (defaultIndex >= 0 ? defaultIndex : 0);

  return (
    <div
      className="mt-16 grid gap-5 md:grid-cols-2 lg:grid-cols-4"
      onMouseLeave={() => setHovered(null)}
    >
      {plans.map((p, i) => {
        const isActive = i === activeIndex;
        return (
          <div
            key={p.name}
            onMouseEnter={() => setHovered(i)}
            onFocus={() => setHovered(i)}
            className={`card-surface relative flex flex-col overflow-hidden p-8 transition-all duration-500 ${
              isActive
                ? "!border-primary/40 shadow-[0_30px_80px_-30px_oklch(0.62_0.24_25_/_45%)]"
                : "opacity-90"
            }`}
          >
            {isActive && (
              <div className="pointer-events-none absolute -right-16 -top-16 h-52 w-52 rounded-full bg-primary/20 blur-3xl transition-opacity duration-500" />
            )}
            <div className="relative flex flex-1 flex-col">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-medium">{p.name}</h3>
                {p.badge && (
                  <span
                    className={`rounded-full border px-2 py-0.5 text-[10px] font-medium uppercase tracking-wider transition-colors duration-300 ${
                      isActive
                        ? "border-primary/30 bg-primary/10 text-primary-glow"
                        : "border-white/15 bg-white/[0.05] text-foreground/60"
                    }`}
                  >
                    {p.badge}
                  </span>
                )}
              </div>
              <div className="md:mt-6 flex items-baseline gap-1">
                <span className="text-5xl font-light tracking-tight text-gradient-soft">{p.price}</span>
                {p.price !== "Custom" && <span className="text-sm text-foreground/45">/mo</span>}
              </div>
              <p className="mt-1 text-[12px] text-foreground/50">{p.tag}</p>

              <div className="my-7 h-px bg-white/[0.06]" />

              <ul className="space-y-3 text-sm text-foreground/85">
                {p.features.map((f) => (
                  <li key={f} className="flex items-start gap-3">
                    <div className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-white/15 bg-white/[0.05]">
                      <Check className="h-2.5 w-2.5 text-foreground/80" strokeWidth={2.5} />
                    </div>
                    <span className="text-[13px]">{f}</span>
                  </li>
                ))}
              </ul>

              <div className="mt-auto pt-8">
                <Link
                  to="/auth"
                  className={`inline-flex w-full items-center justify-center gap-2 rounded-full px-6 py-3 text-sm font-medium transition-all duration-300 ${
                    isActive
                      ? "bg-gradient-to-b from-primary-glow to-primary text-primary-foreground shadow-[0_0_40px_-10px_oklch(0.62_0.24_25_/_75%)] hover:brightness-110"
                      : "border border-white/15 bg-white/[0.03] text-foreground/90 hover:bg-white/[0.08]"
                  }`}
                >
                  {p.cta}
                  <ArrowRight className="h-4 w-4" />
                </Link>
                {p.helper && (
                  <p className="mt-2 text-center text-[11px] text-foreground/45">{p.helper}</p>
                )}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function PricingCTA() {
  const plans = [
    {
      name: "Launch",
      price: "₹1,999",
      tag: "For businesses beginning their AI-powered growth journey.",
      features: [
        "Business DNA Analysis",
        "AI Business Intelligence",
        "1 Growth Blueprint",
        "Meta & Google Ads Readiness",
        "Growth Dashboard",
        "Email Support",
      ],
      cta: "Start Launch",
      highlight: false,
    },
    {
      name: "Growth",
      price: "₹4,999",
      tag: "Everything needed to launch, optimize and scale advertising with AI.",
      badge: "MOST POPULAR",
      features: [
        "AI Campaign Creation",
        "Meta Ads Management",
        "Google Ads Management",
        "Budget Optimization",
        "Daily AI Recommendations",
        "Performance Dashboard",
        "Priority Support",
      ],
      cta: "Start Growing",
      helper: "Less than ₹167/day",
      highlight: true,
    },
    {
      name: "Scale",
      price: "₹9,999",
      tag: "For growing businesses managing multiple campaigns, locations or brands.",
      features: [
        "Unlimited AI Campaigns",
        "Multi-workspace",
        "Advanced Analytics",
        "Competitor Intelligence",
        "AI Performance Forecasting",
        "API & Integrations",
        "Dedicated Success Support",
      ],
      cta: "Scale My Business",
      highlight: false,
    },
    {
      name: "Enterprise",
      price: "Custom",
      tag: "Designed for agencies, franchises, enterprises and high-growth companies.",
      badge: "CONTACT US",
      features: [
        "Dedicated AI Models",
        "Unlimited Workspaces",
        "Multi-user Collaboration",
        "Advanced Security & SSO",
        "White-label Deployment",
        "API Access & Custom Integrations",
        "Dedicated Success Manager",
        "SLA & Priority Infrastructure",
        "Custom AI Automations",
        "Onboarding & Migration Assistance",
      ],
      cta: "Talk to Sales",
      helper: "Built for organizations spending ₹5L+ per month on advertising.",
      highlight: false,
    },
  ];
  return (
    <section className="mx-auto max-w-6xl px-6 chapter">
      <SectionHeader
        eyebrow="Pricing"
        title={
          <>
            <span className="text-gradient-soft">Premium pricing.</span>{" "}
            <span className="italic text-foreground/70">Built to grow your revenue.</span>
          </>
        }
        subtitle="Adora doesn't just analyze your business—it manages Meta Ads, Google Ads, AI optimization, and growth decisions. Invest in an AI Growth Operator, not another marketing tool."
      />

      <PricingGrid plans={plans} />

      {/* Trust strip */}
      <div className="mt-12 flex flex-wrap items-center justify-center gap-x-8 gap-y-3">
        {[
          "Cancel Anytime",
          "Secure Payments",
          "Built for Indian Businesses",
          "No Hidden Charges",
        ].map((item) => (
          <div key={item} className="flex items-center gap-2 text-[13px] text-foreground/60">
            <div className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-white/15 bg-white/[0.05]">
              <Check className="h-2.5 w-2.5 text-foreground/80" strokeWidth={2.5} />
            </div>
            <span>{item}</span>
          </div>
        ))}
      </div>

      {/* Bottom message */}
      <p className="mx-auto mt-8 max-w-xl text-center text-[13px] leading-relaxed text-foreground/50">
        Most businesses spend more on one marketer than on Adora. Our goal is simple: generate more revenue than your monthly subscription costs.
      </p>
    </section>
  );
}
