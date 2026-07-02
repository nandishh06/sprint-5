import { createFileRoute, Link } from "@tanstack/react-router";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import {
  AmbientBackdrop,
  Card,
  ConfidenceBadge,
  LivePulse,
  PageHeader,
  StatusChip,
} from "@/components/mission/primitives";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";
import {
  ArrowUpRight,
  Check,
  Plus,
  RefreshCw,
  Rocket,
  Map as MapIcon,
  Link2,
  CheckCircle2,
  Circle,
} from "lucide-react";

export const Route = createFileRoute("/dashboard")({
  head: () => ({
    meta: [
      { title: "Mission Control — Adora" },
      { name: "description", content: "Your AI Growth Operator for Meta Ads and Google Ads." },
    ],
  }),
  component: DashboardPage,
});

function DashboardPage() {
  return (
    <MissionControlLayout title="Mission Control">
      <div className="relative mx-auto max-w-6xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="Mission Control"
          title={
            <>
              <span className="text-gradient-soft">Adora found 1 opportunity to increase revenue today.</span>
            </>
          }
          subtitle="Your AI Growth Operator has analyzed your Meta & Google campaigns. Approve the move that will grow your revenue."
        />

        {/* Hero: Recommendation (3/5) + Business Health (2/5) */}
        <div className="mt-8 grid gap-6 lg:grid-cols-5">
          <div className="lg:col-span-3">
            <TodaysRecommendation />
          </div>
          <div className="lg:col-span-2">
            <BusinessHealth />
          </div>
        </div>

        {/* 3 + 4: Active campaigns + Today's tasks */}
        <div className="mt-8 grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <ActiveCampaigns />
          </div>
          <TodaysTasks />
        </div>

        {/* 5 + 6: Recent activity + Quick actions */}
        <div className="mt-8 grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <RecentActivity />
          </div>
          <QuickActions />
        </div>
      </div>
    </MissionControlLayout>
  );
}

/* ---------------- 1. Business Health ---------------- */
function BusinessHealth() {
  return (
    <Card className="h-full">
      <div className="space-y-5">
        <div>
          <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
            Growth Score
          </div>
          <div className="mt-2 flex items-end gap-2">
            <div className="text-[2.5rem] font-medium leading-none tracking-tight text-gradient-soft md:text-[3rem]">
              82
            </div>
            <div className="mb-1 flex items-center gap-1 text-xs text-emerald-300/90">
              <ArrowUpRight className="h-3 w-3" />
              +6
            </div>
          </div>
          <p className="mt-1.5 text-xs text-foreground/55">
            Healthy. Momentum improving on Meta.
          </p>
        </div>

        <div className="h-px bg-white/5" />

        <div className="space-y-3">
          <div>
            <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
              Status
            </div>
            <div className="mt-1 flex items-center gap-1.5">
              <LivePulse />
              <span className="text-sm font-medium">Live · optimizing</span>
            </div>
          </div>
          <div>
            <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
              Platforms
            </div>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              <div className="flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1">
                <MetaLogo className="h-2.5 w-auto" />
                <span className="text-[10px]">Meta</span>
                <CheckCircle2 className="h-3 w-3 text-emerald-400" />
              </div>
              <div className="flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1">
                <GoogleLogo className="h-2.5 w-2.5" />
                <span className="text-[10px]">Google</span>
                <span className="text-[9px] text-amber-300/90">Off</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Card>
  );
}

/* ---------------- 2. Today's Recommendation ---------------- */
function TodaysRecommendation() {
  return (
    <Card glow>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-primary-glow">
          <LivePulse tone="primary" />
          Today's AI Recommendation
        </div>
        <ConfidenceBadge value={93} />
      </div>

      <h2 className="mt-6 max-w-2xl text-[1.75rem] font-medium leading-[1.15] tracking-tight text-gradient-soft md:text-[2.25rem]">
        Increase Meta budget by ₹2,000/day on <span className="italic">Summer Sale — Broad</span>.
      </h2>
      <p className="mt-3 max-w-xl text-[15px] leading-[1.6] text-foreground/60">
        This campaign's ROAS jumped to 4.1× yesterday and it's still under-spending its cap.
        Reallocating from the paused Google search campaign gets you an expected +18% ROAS this week.
      </p>

      <div className="mt-6 flex flex-wrap gap-2 text-[11px] font-mono text-foreground/55">
        <span className="rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1">
          Expected ROAS +18%
        </span>
        <span className="rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1">
          +₹42k projected revenue / 7d
        </span>
        <span className="rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1">
          Meta · IN
        </span>
      </div>

      <div className="mt-7 flex flex-wrap items-center gap-3">
        <button className="btn-lift inline-flex items-center gap-2 rounded-full bg-gradient-to-b from-primary-glow to-primary px-5 py-2.5 text-sm font-medium text-primary-foreground shadow-[0_0_40px_-10px_oklch(0.62_0.24_25_/_75%)] hover:brightness-110">
          <Check className="h-4 w-4" /> Approve
        </button>
        <button className="btn-lift inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.03] px-5 py-2.5 text-sm text-foreground/80 hover:bg-white/[0.06]">
          Show reasoning
        </button>
        <button className="text-sm text-foreground/45 hover:text-foreground/70">Dismiss</button>
      </div>
    </Card>
  );
}

/* ---------------- 3. Active Campaigns ---------------- */
function ActiveCampaigns() {
  const rows = [
    { platform: "meta" as const, name: "Summer Sale — Broad", budget: "₹4,000/d", spend: "₹3,120", roas: "4.1×", status: "Live" },
    { platform: "meta" as const, name: "Retargeting — 30d", budget: "₹1,500/d", spend: "₹1,480", roas: "6.2×", status: "Live" },
    { platform: "google" as const, name: "Brand Search", budget: "₹800/d", spend: "₹640", roas: "5.8×", status: "Live" },
    { platform: "meta" as const, name: "New Collection", budget: "₹2,000/d", spend: "₹210", roas: "1.4×", status: "Learning" },
  ];
  return (
    <Card className="p-0 overflow-hidden">
      <div className="flex items-center justify-between border-b border-white/5 px-6 py-4 md:px-8">
        <div>
          <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
            Active Campaigns
          </div>
          <div className="mt-1 text-[15px] font-medium">4 running · Meta &amp; Google</div>
        </div>
        <Link
          to="/campaigns"
          className="text-xs text-foreground/60 hover:text-foreground/90"
        >
          View all →
        </Link>
      </div>
      <div className="divide-y divide-white/5">
        {rows.map((r) => (
          <Link
            key={r.name}
            to="/campaigns"
            className="hover-glow-primary grid grid-cols-12 items-center gap-3 border border-transparent px-6 py-4 text-sm md:px-8"
          >
            <div className="col-span-6 flex items-center gap-3">
              <div className="flex h-7 w-7 items-center justify-center rounded-md border border-white/10 bg-white/[0.03]">
                {r.platform === "meta" ? <MetaLogo className="h-2.5 w-auto" /> : <GoogleLogo className="h-3 w-3" />}
              </div>
              <span className="truncate font-medium text-foreground/90">{r.name}</span>
            </div>
            <div className="col-span-2 text-foreground/60">{r.budget}</div>
            <div className="col-span-1 tabular-nums text-foreground/60">{r.spend}</div>
            <div className="col-span-1 tabular-nums text-emerald-300/90">{r.roas}</div>
            <div className="col-span-2 flex justify-end">
              <StatusChip label={r.status} tone={r.status === "Live" ? "success" : "warn"} />
            </div>
          </Link>
        ))}
      </div>
    </Card>
  );
}

/* ---------------- 4. Today's Tasks ---------------- */
function TodaysTasks() {
  const tasks = [
    { icon: Link2, label: "Connect Google Ads", done: false, primary: true },
    { icon: Check, label: "Approve creative for Retargeting", done: false },
    { icon: Rocket, label: "Launch New Collection campaign", done: false },
    { icon: Check, label: "Reviewed weekly ROAS report", done: true },
  ];
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
        Today's Tasks
      </div>
      <ul className="mt-5 space-y-3">
        {tasks.map((t) => {
          const Icon = t.icon;
          return (
            <li
              key={t.label}
              className="hover-glow-primary flex cursor-pointer items-center gap-3 rounded-xl border border-white/5 bg-white/[0.02] px-3.5 py-3"
            >
              <div
                className={`flex h-7 w-7 items-center justify-center rounded-md ${
                  t.done ? "border border-emerald-400/20 bg-emerald-400/10 text-emerald-300" : "border border-white/10 bg-white/[0.04] text-foreground/70"
                }`}
              >
                {t.done ? <Check className="h-3.5 w-3.5" /> : <Icon className="h-3.5 w-3.5" />}
              </div>
              <span className={`flex-1 text-sm ${t.done ? "text-foreground/40 line-through" : "text-foreground/85"}`}>
                {t.label}
              </span>
              {t.primary && <span className="text-[10px] font-mono uppercase tracking-wider text-primary-glow">Do next</span>}
            </li>
          );
        })}
      </ul>
    </Card>
  );
}

/* ---------------- 5. Recent AI Activity ---------------- */
function RecentActivity() {
  const items = [
    { when: "Now",         what: "Detected under-spend on Summer Sale — recommending budget increase.", conf: 93 },
    { when: "Today · 09:12", what: "Paused underperforming ad set: Lookalike 3% India.",                conf: 88 },
    { when: "Today · 07:04", what: "Refreshed audience segments from latest orders.",                    conf: 91 },
    { when: "Yesterday",   what: "Shifted ₹1,200 from Google Display to Meta Retargeting.",             conf: 90 },
    { when: "Yesterday",   what: "New creative variant generated for Retargeting — 30d.",                conf: 84 },
  ];
  return (
    <Card>
      <div className="flex items-center justify-between">
        <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
          Recent AI Activity
        </div>
        <Link to="/insights" className="text-xs text-foreground/60 hover:text-foreground/90">
          Full memory →
        </Link>
      </div>
      <ol className="relative mt-6 space-y-5 border-l border-white/10 pl-6">
        {items.map((it, i) => (
          <li key={i} className="relative">
            <span className="absolute -left-[29px] top-1 flex h-4 w-4 items-center justify-center rounded-full bg-background ring-2 ring-white/20">
              <Circle className="h-1.5 w-1.5 fill-primary-glow text-primary-glow" />
            </span>
            <Link
              to="/insights"
              className="hover-glow-primary block rounded-lg border border-transparent -mx-2 px-2 py-1.5"
            >
              <div className="flex items-baseline justify-between gap-3">
                <span className="text-[13px] font-medium text-foreground/90">{it.what}</span>
                <span className="shrink-0 font-mono text-[11px] text-foreground/40">{it.when}</span>
              </div>
              <div className="mt-1.5">
                <ConfidenceBadge value={it.conf} />
              </div>
            </Link>
          </li>
        ))}
      </ol>
    </Card>
  );
}

/* ---------------- 6. Quick Actions ---------------- */
function QuickActions() {
  const actions = [
    { icon: Plus, label: "Create Campaign", to: "/campaigns" as const },
    { icon: MapIcon, label: "Generate Blueprint", to: "/blueprint" as const },
    { icon: Link2, label: "Connect Account", to: "/settings" as const },
    { icon: RefreshCw, label: "Refresh Data", to: "/dashboard" as const },
  ];
  return (
    <Card>
      <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/40">
        Quick Actions
      </div>
      <div className="mt-5 grid grid-cols-2 gap-3">
        {actions.map((a) => {
          const Icon = a.icon;
          return (
            <Link
              key={a.label}
              to={a.to}
              className="hover-glow-primary btn-lift group flex flex-col items-start gap-3 rounded-xl border border-white/10 bg-white/[0.03] p-4"
            >
              <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] text-foreground/80 group-hover:text-primary-glow">
                <Icon className="h-4 w-4" />
              </div>
              <span className="text-sm font-medium">{a.label}</span>
            </Link>
          );
        })}
      </div>
    </Card>
  );
}
