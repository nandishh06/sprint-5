import { createFileRoute } from "@tanstack/react-router";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import {
  AmbientBackdrop,
  Card,
  ConfidenceBadge,
  PageHeader,
} from "@/components/mission/primitives";
import { Dna, Users, Radar, Megaphone, Plus, RefreshCw } from "lucide-react";
import type { ReactNode } from "react";

export const Route = createFileRoute("/business")({
  head: () => ({ meta: [{ title: "Business DNA — Adora" }] }),
  component: BusinessPage,
});

function BusinessPage() {
  return (
    <MissionControlLayout title="Business DNA">
      <div className="relative mx-auto max-w-6xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="Business DNA"
          title={
            <>
              <span className="text-gradient-soft">What Adora knows about</span>{" "}
              <span className="italic text-gradient-accent">your business.</span>
            </>
          }
          subtitle="A living model of your business, audience, competitors and brand — the foundation for every ad decision."
          actions={
            <button className="btn-lift inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.03] px-4 py-2 text-sm hover:bg-white/[0.06]">
              <RefreshCw className="h-3.5 w-3.5" /> Refresh
            </button>
          }
        />

        <div className="grid gap-6 md:grid-cols-2">
          <Section
            icon={<Dna className="h-4 w-4" />}
            eyebrow="Business"
            title="Direct-to-consumer skincare, India"
            confidence={92}
            summary="Premium clean-beauty D2C brand focused on repeat purchase. Strong AOV (₹1,850), 38% returning customers, best sellers are the vitamin-C serum and SPF."
            missing={["Wholesale channels", "Offline retail stores"]}
          />
          <Section
            icon={<Users className="h-4 w-4" />}
            eyebrow="Audience"
            title="3 core segments identified"
            confidence={86}
            summary="Women 24–34 in Tier-1 cities driving 61% of revenue. Skincare-curious first-timers and loyal repeat buyers form the other two. High Instagram intent, low Google search volume."
            missing={["Male grooming interest", "Tier-2 city intent signals"]}
          />
          <Section
            icon={<Radar className="h-4 w-4" />}
            eyebrow="Competitors"
            title="4 direct competitors on Meta"
            confidence={78}
            summary="Minimalist and The Ordinary dominate share of voice. Two Indian D2C brands are outbidding you on lookalike audiences. Your differentiation: dermatologist-tested + subscription pricing."
            missing={["Google Ads competitive data"]}
          />
          <Section
            icon={<Megaphone className="h-4 w-4" />}
            eyebrow="Brand"
            title="Warm, confident, science-led"
            confidence={90}
            summary="Voice reads calm and evidence-based. Consistently uses ingredient-first language and outcome claims. Visual identity leans editorial with soft neutrals and single-product hero shots."
            missing={["Video ad guidelines"]}
          />
        </div>
      </div>
    </MissionControlLayout>
  );
}

function Section({
  icon,
  eyebrow,
  title,
  confidence,
  summary,
  missing,
}: {
  icon: ReactNode;
  eyebrow: string;
  title: string;
  confidence: number;
  summary: string;
  missing: string[];
}) {
  return (
    <Card>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-foreground/45">
          <span className="flex h-6 w-6 items-center justify-center rounded-md border border-white/10 bg-white/[0.04] text-foreground/80">
            {icon}
          </span>
          {eyebrow}
        </div>
        <ConfidenceBadge value={confidence} />
      </div>

      <h3 className="mt-5 text-xl font-medium tracking-tight text-gradient-soft md:text-2xl">
        {title}
      </h3>

      <p className="mt-3 text-[14px] leading-[1.65] text-foreground/60">{summary}</p>

      {missing.length > 0 && (
        <div className="mt-6 border-t border-white/5 pt-4">
          <div className="mb-2 text-[10px] uppercase tracking-[0.22em] text-foreground/40">
            Missing information
          </div>
          <div className="flex flex-wrap gap-2">
            {missing.map((m) => (
              <button
                key={m}
                className="inline-flex items-center gap-1.5 rounded-full border border-amber-400/20 bg-amber-400/5 px-2.5 py-1 text-[11px] text-amber-200/90 hover:border-amber-400/40"
              >
                <Plus className="h-3 w-3" /> {m}
              </button>
            ))}
          </div>
        </div>
      )}
    </Card>
  );
}
