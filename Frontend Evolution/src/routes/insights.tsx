import { createFileRoute } from "@tanstack/react-router";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import {
  AmbientBackdrop,
  ConfidenceBadge,
  PageHeader,
} from "@/components/mission/primitives";
import { Brain, TrendingUp, TrendingDown, Users, Radar, Sparkles } from "lucide-react";
import type { ReactNode } from "react";

export const Route = createFileRoute("/insights")({
  head: () => ({ meta: [{ title: "Insights — Adora" }] }),
  component: InsightsPage,
});

interface Entry {
  icon: ReactNode;
  what: string;
  detail?: string;
  conf?: number;
}

const GROUPS: { label: string; items: Entry[] }[] = [
  {
    label: "Today",
    items: [
      {
        icon: <TrendingUp className="h-3.5 w-3.5" />,
        what: "Adora increased Meta budget on Summer Sale — Broad by ₹2,000/day.",
        detail: "Expected ROAS +18% based on 7-day trend.",
        conf: 94,
      },
      {
        icon: <Sparkles className="h-3.5 w-3.5" />,
        what: "Generated 3 new creative variants for Retargeting — 30d.",
        conf: 87,
      },
    ],
  },
  {
    label: "Yesterday",
    items: [
      {
        icon: <TrendingDown className="h-3.5 w-3.5" />,
        what: "Google CTR dropped on SPF Non-Brand — recommendation queued.",
        detail: "CTR fell from 2.9% → 2.1% over 3 days.",
        conf: 82,
      },
      {
        icon: <Radar className="h-3.5 w-3.5" />,
        what: "New competitor detected: Minimalist launched a lookalike creative.",
        conf: 76,
      },
    ],
  },
  {
    label: "Earlier this week",
    items: [
      {
        icon: <Users className="h-3.5 w-3.5" />,
        what: "Audience expanded to include 24–27 age band based on recent purchases.",
        conf: 90,
      },
      {
        icon: <Brain className="h-3.5 w-3.5" />,
        what: "Updated business model: added subscription pricing as key differentiator.",
        conf: 93,
      },
    ],
  },
];

function InsightsPage() {
  return (
    <MissionControlLayout title="Insights">
      <div className="relative mx-auto max-w-3xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="AI Memory"
          title={
            <>
              <span className="text-gradient-soft">Everything Adora has</span>{" "}
              <span className="italic text-gradient-accent">learned and done.</span>
            </>
          }
          subtitle="A running log of decisions, discoveries and optimizations — so you always know why your ads look the way they do."
        />

        <div className="space-y-12">
          {GROUPS.map((g) => (
            <section key={g.label}>
              <div className="mb-5 text-[11px] uppercase tracking-[0.22em] text-foreground/40">
                {g.label}
              </div>
              <ol className="relative space-y-6 border-l border-white/10 pl-8">
                {g.items.map((it, i) => (
                  <li key={i} className="relative">
                    <span className="absolute -left-[41px] top-0 flex h-7 w-7 items-center justify-center rounded-full border border-white/10 bg-background text-foreground/70 shadow-[0_0_0_4px_oklch(0.13_0.03_265)]">
                      {it.icon}
                    </span>
                    <div className="card-surface p-5">
                      <p className="text-[14px] leading-[1.55] text-foreground/90">{it.what}</p>
                      {it.detail && (
                        <p className="mt-2 text-[13px] leading-[1.55] text-foreground/55">
                          {it.detail}
                        </p>
                      )}
                      {typeof it.conf === "number" && (
                        <div className="mt-3">
                          <ConfidenceBadge value={it.conf} />
                        </div>
                      )}
                    </div>
                  </li>
                ))}
              </ol>
            </section>
          ))}
        </div>
      </div>
    </MissionControlLayout>
  );
}
