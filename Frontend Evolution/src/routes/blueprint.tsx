import { createFileRoute } from "@tanstack/react-router";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import {
  AmbientBackdrop,
  Card,
  ConfidenceBadge,
  PageHeader,
} from "@/components/mission/primitives";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";
import { Check, ArrowUpRight } from "lucide-react";

export const Route = createFileRoute("/blueprint")({
  head: () => ({ meta: [{ title: "Growth Blueprint — Adora" }] }),
  component: BlueprintPage,
});

function BlueprintPage() {
  return (
    <MissionControlLayout title="Growth Blueprint">
      <div className="relative mx-auto max-w-6xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="Growth Blueprint"
          title={
            <>
              <span className="text-gradient-soft">Your 90-day plan to</span>{" "}
              <span className="italic text-gradient-accent">grow revenue.</span>
            </>
          }
          subtitle="Adora studied your business, competitors and audience, then drafted the plan below. Approve to let Adora execute it on Meta and Google Ads."
          actions={<ConfidenceBadge value={91} />}
        />

        {/* Executive Summary */}
        <Card glow>
          <div className="text-[11px] uppercase tracking-[0.22em] text-primary-glow">
            Executive Summary
          </div>
          <h2 className="mt-4 max-w-3xl text-[1.75rem] font-medium leading-[1.2] tracking-tight text-gradient-soft md:text-[2rem]">
            Double down on Meta retargeting and add branded Google Search to capture warm demand.
          </h2>
          <p className="mt-4 max-w-2xl text-[15px] leading-[1.65] text-foreground/60">
            Your best-selling SKUs already have strong repeat purchase behavior. We'll shift 70% of
            spend to Meta (prospecting + retargeting) and 30% to Google (brand + high-intent
            keywords) to grow ROAS from 3.2× to a target of 4.4× within 90 days.
          </p>
        </Card>

        {/* Budget + Platform */}
        <div className="mt-6 grid gap-6 lg:grid-cols-2">
          <BudgetCard />
          <PlatformCard />
        </div>

        {/* 90-day plan */}
        <div className="mt-6">
          <NinetyDayPlan />
        </div>

        {/* Expected outcomes */}
        <div className="mt-6 grid gap-6 md:grid-cols-2">
          <StatCard label="Expected ROAS" from="3.2×" to="4.4×" />
          <StatCard label="Expected Revenue (90d)" from="₹18.4L" to="₹27.9L" />
        </div>

        {/* Approve */}
        <div className="mt-10 flex flex-col items-center gap-3 text-center">
          <button className="btn-lift inline-flex items-center gap-2 rounded-full bg-gradient-to-b from-primary-glow to-primary px-8 py-4 text-[15px] font-medium text-primary-foreground shadow-[0_0_60px_-10px_oklch(0.62_0.24_25_/_75%)] hover:brightness-110">
            <Check className="h-4 w-4" /> Approve blueprint &amp; start executing
          </button>
          <p className="text-xs text-foreground/45">
            You can pause or edit any campaign at any time.
          </p>
        </div>
      </div>
    </MissionControlLayout>
  );
}

function BudgetCard() {
  const total = 180000;
  const meta = 126000;
  const google = 54000;
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">
        Budget Recommendation
      </div>
      <div className="mt-4 flex items-baseline gap-2">
        <span className="text-4xl font-medium tracking-tight text-gradient-soft">
          ₹{total.toLocaleString("en-IN")}
        </span>
        <span className="text-sm text-foreground/50">/ month</span>
      </div>
      <p className="mt-2 text-sm text-foreground/55">Total monthly ad spend across Meta + Google.</p>

      <div className="mt-6 space-y-4">
        <BudgetRow
          logo={<MetaLogo className="h-3 w-auto" />}
          label="Meta Ads"
          amount={meta}
          share={70}
          tone="primary"
        />
        <BudgetRow
          logo={<GoogleLogo className="h-3.5 w-3.5" />}
          label="Google Ads"
          amount={google}
          share={30}
          tone="sky"
        />
      </div>
    </Card>
  );
}

function BudgetRow({
  logo,
  label,
  amount,
  share,
  tone,
}: {
  logo: React.ReactNode;
  label: string;
  amount: number;
  share: number;
  tone: "primary" | "sky";
}) {
  const grad = tone === "primary" ? "from-primary to-primary-glow" : "from-sky-400 to-sky-300";
  return (
    <div>
      <div className="mb-2 flex items-center justify-between text-sm">
        <div className="flex items-center gap-2">
          {logo}
          <span className="font-medium">{label}</span>
        </div>
        <div className="flex items-center gap-3 tabular-nums">
          <span className="text-foreground/60">₹{amount.toLocaleString("en-IN")}</span>
          <span className="text-foreground/40">{share}%</span>
        </div>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-white/[0.05]">
        <div
          className={`h-full rounded-full bg-gradient-to-r ${grad}`}
          style={{ width: `${share}%` }}
        />
      </div>
    </div>
  );
}

function PlatformCard() {
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">
        Platform Recommendation
      </div>
      <div className="mt-5 space-y-4">
        <PlatformRow
          logo={<MetaLogo className="h-3 w-auto" />}
          name="Meta Ads"
          score={94}
          reason="Instagram-first audience with high visual intent. Best channel for prospecting + retargeting your D2C SKUs."
        />
        <PlatformRow
          logo={<GoogleLogo className="h-3.5 w-3.5" />}
          name="Google Ads"
          score={71}
          reason="Capture branded searches and high-intent SPF/serum keywords. Small but profitable Search-first budget."
        />
      </div>
    </Card>
  );
}

function PlatformRow({
  logo,
  name,
  score,
  reason,
}: {
  logo: React.ReactNode;
  name: string;
  score: number;
  reason: string;
}) {
  return (
    <div className="rounded-xl border border-white/5 bg-white/[0.02] p-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {logo}
          <span className="font-medium">{name}</span>
        </div>
        <span className="font-mono text-xs text-foreground/60">fit {score}</span>
      </div>
      <p className="mt-2 text-[13px] leading-[1.55] text-foreground/55">{reason}</p>
    </div>
  );
}

function NinetyDayPlan() {
  const phases = [
    {
      window: "Days 1–30",
      title: "Foundation",
      bullets: [
        "Launch Meta prospecting (broad + interest) with 3 creative angles",
        "Turn on Google branded search",
        "Instrument pixel + conversion API",
      ],
    },
    {
      window: "Days 31–60",
      title: "Scale winners",
      bullets: [
        "Double budget on top-ROAS ad sets",
        "Add Meta retargeting (30/60/90-day)",
        "Expand Google Search to top 20 non-brand keywords",
      ],
    },
    {
      window: "Days 61–90",
      title: "Compound",
      bullets: [
        "Add lookalike audiences from top-value buyers",
        "Introduce video creatives on Meta Reels",
        "Test Google PMax for full-funnel coverage",
      ],
    },
  ];
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">
        90-Day Plan
      </div>
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        {phases.map((p) => (
          <div key={p.window} className="rounded-xl border border-white/5 bg-white/[0.02] p-5">
            <div className="text-[10px] uppercase tracking-[0.22em] text-foreground/40">
              {p.window}
            </div>
            <div className="mt-2 text-[15px] font-medium">{p.title}</div>
            <ul className="mt-4 space-y-2">
              {p.bullets.map((b) => (
                <li key={b} className="flex items-start gap-2 text-[13px] leading-[1.55] text-foreground/65">
                  <Check className="mt-0.5 h-3.5 w-3.5 shrink-0 text-primary-glow" />
                  <span>{b}</span>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </Card>
  );
}

function StatCard({ label, from, to }: { label: string; from: string; to: string }) {
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">{label}</div>
      <div className="mt-4 flex items-end gap-4">
        <div>
          <div className="text-[11px] text-foreground/40">Today</div>
          <div className="text-2xl font-medium text-foreground/70">{from}</div>
        </div>
        <ArrowUpRight className="mb-1 h-5 w-5 text-emerald-300/80" />
        <div>
          <div className="text-[11px] text-foreground/40">In 90 days</div>
          <div className="text-4xl font-medium tracking-tight text-gradient-soft">{to}</div>
        </div>
      </div>
    </Card>
  );
}
