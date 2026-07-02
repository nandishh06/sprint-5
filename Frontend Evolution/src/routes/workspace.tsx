import { createFileRoute, Link } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import {
  ArrowRight,
  Building2,
  Globe,
  Shield,
  Check,
  Sparkles,
  Loader2,
  Clock,
} from "lucide-react";
import { Input } from "@/components/ui/input";
import adoraLogo from "@/assets/adora-labs-logo.png.asset.json";

export const Route = createFileRoute("/workspace")({
  head: () => ({ meta: [{ title: "Create your workspace — Adora" }] }),
  component: WorkspacePage,
});

/* ------------------------------------------------------------------ */
/*  Ambient background — particles + neural mesh + radial lighting    */
/* ------------------------------------------------------------------ */
function AmbientBackground() {
  const particles = Array.from({ length: 22 }).map((_, i) => {
    const seed = (i * 9301 + 49297) % 233280;
    const r = seed / 233280;
    const r2 = ((i * 1103515245 + 12345) % 2147483647) / 2147483647;
    return {
      left: `${(r * 100).toFixed(2)}%`,
      top: `${(r2 * 100).toFixed(2)}%`,
      dur: `${(10 + r * 14).toFixed(2)}s`,
      delay: `${(r2 * -12).toFixed(2)}s`,
      x: `${((r - 0.5) * 30).toFixed(1)}px`,
      op: (0.2 + r2 * 0.3).toFixed(2),
      i,
    };
  });

  const nodes = [
    { x: 15, y: 22 }, { x: 48, y: 12 }, { x: 84, y: 28 },
    { x: 26, y: 58 }, { x: 74, y: 52 }, { x: 52, y: 76 },
    { x: 10, y: 82 }, { x: 90, y: 78 },
  ];

  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 -z-10 overflow-hidden">
      <div className="absolute left-1/2 top-0 h-[600px] w-[900px] -translate-x-1/2 bg-[radial-gradient(ellipse_at_center,oklch(0.55_0.22_285_/_10%),transparent_70%)]" />
      <div className="absolute bottom-0 left-1/2 h-[400px] w-[700px] -translate-x-1/2 bg-[radial-gradient(ellipse_at_center,oklch(0.62_0.24_25_/_6%),transparent_70%)]" />

      <svg
        className="absolute inset-0 h-full w-full opacity-[0.035]"
        viewBox="0 0 100 100"
        preserveAspectRatio="none"
      >
        {nodes.map((n, i) =>
          nodes.slice(i + 1).map((m, j) => (
            <line
              key={`l-${i}-${j}`}
              x1={n.x}
              y1={n.y}
              x2={m.x}
              y2={m.y}
              stroke="oklch(1 0 0)"
              strokeWidth="0.12"
              className="animate-orbit-pulse"
              style={{ animationDelay: `${(i + j) * 0.35}s` }}
            />
          ))
        )}
        {nodes.map((n, i) => (
          <circle
            key={`n-${i}`}
            cx={n.x}
            cy={n.y}
            r="0.35"
            fill="oklch(0.85 0.02 250)"
            className="animate-orbit-pulse"
            style={{ animationDelay: `${i * 0.25}s` }}
          />
        ))}
      </svg>

      {particles.map((p) => (
        <span
          key={p.i}
          className="particle"
          style={{
            left: p.left,
            top: p.top,
            ["--p-dur" as string]: p.dur,
            ["--p-delay" as string]: p.delay,
            ["--p-x" as string]: p.x,
            ["--p-op" as string]: p.op,
          }}
        />
      ))}

      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_50%,oklch(0.13_0.03_265_/_55%)_100%)]" />
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Step Progress                                                     */
/* ------------------------------------------------------------------ */
const STEPS = ["Workspace", "Business", "Goals", "Launch"] as const;

function StepProgress({ current }: { current: number }) {
  return (
    <div className="mx-auto w-full max-w-[520px]">
      <div className="flex items-center justify-between">
        {STEPS.map((label, i) => {
          const state =
            i < current ? "done" : i === current ? "active" : "pending";
          return (
            <div key={label} className="flex flex-1 items-center last:flex-none">
              <div className="flex flex-col items-center gap-2">
                <div
                  className={
                    "relative flex h-8 w-8 items-center justify-center rounded-full border text-[11px] font-medium transition-all duration-300 " +
                    (state === "done"
                      ? "border-primary/40 bg-primary/15 text-primary"
                      : state === "active"
                      ? "border-primary/60 bg-gradient-to-br from-primary to-primary-glow text-primary-foreground shadow-[0_0_18px_-2px_oklch(0.62_0.24_25_/_55%)]"
                      : "border-white/10 bg-white/[0.02] text-muted-foreground/60")
                  }
                >
                  {state === "done" ? (
                    <Check className="h-3.5 w-3.5" />
                  ) : (
                    i + 1
                  )}
                </div>
                <span
                  className={
                    "text-[11px] font-medium tracking-wide transition-colors " +
                    (state === "pending"
                      ? "text-muted-foreground/50"
                      : "text-foreground/85")
                  }
                >
                  {label}
                </span>
              </div>
              {i < STEPS.length - 1 && (
                <div className="relative mx-3 -mt-6 h-px flex-1 overflow-hidden bg-white/[0.06]">
                  <div
                    className="absolute inset-y-0 left-0 bg-gradient-to-r from-primary to-primary-glow transition-all duration-500"
                    style={{ width: i < current ? "100%" : "0%" }}
                  />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Live AI Preview — Business DNA analysis simulation                */
/* ------------------------------------------------------------------ */
function LivePreview({ website }: { website: string }) {
  const hasSite = website.trim().length > 3;
  const [phase, setPhase] = useState(0); // 0 idle, 1 detected, 2 industry, 3 icp, 4 competitors

  useEffect(() => {
    if (!hasSite) {
      setPhase(0);
      return;
    }
    setPhase(1);
    const t1 = setTimeout(() => setPhase(2), 700);
    const t2 = setTimeout(() => setPhase(3), 1600);
    const t3 = setTimeout(() => setPhase(4), 2600);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
    };
  }, [hasSite, website]);

  const confidence = phase === 0 ? 0 : phase === 1 ? 32 : phase === 2 ? 58 : phase === 3 ? 74 : 87;

  const Row = ({
    label,
    value,
    loading,
    done,
  }: {
    label: string;
    value: string;
    loading?: boolean;
    done?: boolean;
  }) => (
    <div className="flex items-start justify-between gap-4 border-b border-white/[0.05] py-3 last:border-b-0">
      <span className="text-[11px] font-medium uppercase tracking-widest text-muted-foreground/70">
        {label}
      </span>
      <span className="flex items-center gap-1.5 text-right text-sm text-foreground/90">
        {loading && (
          <Loader2 className="h-3 w-3 animate-spin text-primary/70" />
        )}
        {done && <Check className="h-3 w-3 text-emerald-400/80" />}
        <span className={loading ? "text-muted-foreground/60" : ""}>{value}</span>
      </span>
    </div>
  );

  return (
    <div className="glass-card relative overflow-hidden rounded-2xl p-6">
      {/* Header */}
      <div className="mb-5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="relative">
            <div className="h-2 w-2 rounded-full bg-emerald-400" />
            <div className="absolute inset-0 h-2 w-2 animate-ping rounded-full bg-emerald-400/60" />
          </div>
          <span className="text-[11px] font-medium uppercase tracking-widest text-muted-foreground/80">
            Live · Business DNA
          </span>
        </div>
        <Sparkles className="h-3.5 w-3.5 text-primary/70" />
      </div>

      {/* Rows */}
      <div className="space-y-0">
        <Row
          label="Website"
          value={hasSite ? "Detected" : "Waiting for input"}
          done={hasSite}
        />
        <Row
          label="Industry"
          value={phase >= 2 ? "SaaS · B2B" : "Analyzing…"}
          loading={hasSite && phase < 2}
          done={phase >= 2}
        />
        <Row
          label="ICP"
          value={phase >= 3 ? "Growth-stage founders" : "Searching…"}
          loading={hasSite && phase < 3 && phase >= 1}
          done={phase >= 3}
        />
        <Row
          label="Competitors"
          value={phase >= 4 ? "12 matched" : "Scanning…"}
          loading={hasSite && phase < 4 && phase >= 1}
          done={phase >= 4}
        />
      </div>

      {/* Confidence */}
      <div className="mt-6">
        <div className="flex items-baseline justify-between">
          <span className="text-[11px] font-medium uppercase tracking-widest text-muted-foreground/70">
            Confidence
          </span>
          <span className="tabular-nums text-sm font-medium text-foreground/90">
            {confidence}%
          </span>
        </div>
        <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-white/[0.05]">
          <div
            className="h-full rounded-full bg-gradient-to-r from-primary to-primary-glow transition-all duration-700 ease-out"
            style={{ width: `${confidence}%` }}
          />
        </div>
      </div>

      {/* Micro status */}
      <div className="mt-5 flex items-center gap-2 text-[11px] text-muted-foreground/60">
        <Loader2
          className={
            "h-3 w-3 " +
            (hasSite && phase < 4 ? "animate-spin text-primary/70" : "opacity-30")
          }
        />
        {!hasSite
          ? "Enter a website to begin analysis"
          : phase < 4
          ? "Building your Business DNA…"
          : "Blueprint preview ready"}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Page                                                              */
/* ------------------------------------------------------------------ */
function WorkspacePage() {
  const [name, setName] = useState("");
  const [website, setWebsite] = useState("");
  const canContinue = name.trim().length > 1;

  return (
    <div className="relative min-h-screen px-6 py-10">
      <AmbientBackground />

      {/* Top bar */}
      <div className="mx-auto flex w-full max-w-6xl items-center justify-between">
        <Link to="/" className="flex items-center gap-2">
          <img
            src={adoraLogo.url}
            alt="Adora Labs"
            className="h-8 w-auto [filter:drop-shadow(0_0_10px_oklch(0.62_0.24_25_/_28%))]"
          />
        </Link>
        <div className="flex items-center gap-2 text-[11px] text-muted-foreground/70">
          <Clock className="h-3 w-3" />
          <span>≈ 2 minutes remaining</span>
        </div>
      </div>

      {/* Progress */}
      <div className="mt-10">
        <StepProgress current={0} />
      </div>

      {/* Content */}
      <div className="mx-auto mt-12 grid w-full max-w-6xl gap-8 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-start">
        {/* Onboarding card */}
        <div className="mx-auto w-full max-w-[720px]">
          <div className="glass-card rounded-2xl p-8 shadow-[0_8px_32px_-12px_oklch(0_0_0_/_45%)] sm:p-10">
            {/* Header */}
            <div className="mb-10">
              <div className="mb-3 inline-flex items-center gap-1.5 rounded-full border border-white/[0.08] bg-white/[0.03] px-2.5 py-1 text-[10px] font-medium uppercase tracking-widest text-muted-foreground/80">
                <Sparkles className="h-3 w-3 text-primary/80" />
                Step 1 · Workspace
              </div>
              <h1 className="text-3xl font-semibold tracking-tight text-foreground sm:text-[2rem]">
                Create your workspace
              </h1>
              <p className="mt-4 max-w-xl text-sm leading-relaxed text-muted-foreground">
                Adora uses your workspace to build your{" "}
                <span className="text-foreground/90">Business DNA</span>,
                understand your market, and personalize your growth blueprint.
              </p>
            </div>

            {/* Form */}
            <form
              className="space-y-6"
              onSubmit={(e) => e.preventDefault()}
            >
              {/* Workspace name */}
              <div className="space-y-2">
                <label className="text-xs font-medium tracking-wide text-foreground/80">
                  Workspace name
                </label>
                <div className="relative">
                  <Building2 className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground/60" />
                  <Input
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Acme, Inc."
                    className="h-14 rounded-xl border-white/[0.08] bg-white/[0.03] pl-11 pr-4 text-base transition-all duration-300 placeholder:text-muted-foreground/40 hover:border-white/[0.16] focus-visible:border-primary/40 focus-visible:ring-2 focus-visible:ring-primary/20"
                  />
                </div>
              </div>

              {/* Website */}
              <div className="space-y-2">
                <label className="text-xs font-medium tracking-wide text-foreground/80">
                  Website
                </label>
                <div className="relative">
                  <Globe className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground/60" />
                  <Input
                    value={website}
                    onChange={(e) => setWebsite(e.target.value)}
                    placeholder="https://company.com"
                    className="h-14 rounded-xl border-white/[0.08] bg-white/[0.03] pl-11 pr-4 text-base transition-all duration-300 placeholder:text-muted-foreground/40 hover:border-white/[0.16] focus-visible:border-primary/40 focus-visible:ring-2 focus-visible:ring-primary/20"
                  />
                </div>
                <p className="pt-1 text-xs leading-relaxed text-muted-foreground/70">
                  We&apos;ll analyze your public website to generate your first
                  Business DNA and growth blueprint.
                </p>
              </div>

              {/* CTA */}
              <div className="pt-2">
                <Link
                  to="/business"
                  aria-disabled={!canContinue}
                  className={
                    "group btn-lift relative inline-flex h-14 w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-primary to-primary-glow text-sm font-medium text-primary-foreground shadow-[0_0_24px_-4px_oklch(0.62_0.24_25_/_40%)] transition-all duration-300 hover:shadow-[0_0_32px_-2px_oklch(0.62_0.24_25_/_50%)] " +
                    (!canContinue ? "pointer-events-none opacity-60" : "")
                  }
                >
                  Continue
                  <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
                </Link>
                <p className="mt-3 text-center text-xs text-muted-foreground/60">
                  We&apos;ll analyze your website next
                </p>
              </div>
            </form>

            {/* Divider */}
            <div className="my-8 h-px bg-gradient-to-r from-transparent via-white/[0.08] to-transparent" />

            {/* Meta row */}
            <div className="flex flex-wrap items-center justify-between gap-3 text-[11px] text-muted-foreground/60">
              <span>Step 1 of 4</span>
              <div className="flex flex-wrap items-center gap-4">
                <span className="inline-flex items-center gap-1.5">
                  <Shield className="h-3 w-3" /> Secure
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Check className="h-3 w-3" /> GDPR compliant
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Check className="h-3 w-3" /> You can edit this later
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Live preview */}
        <div className="lg:sticky lg:top-10">
          <LivePreview website={website} />
        </div>
      </div>
    </div>
  );
}
