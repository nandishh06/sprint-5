import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { MissionControlLayout } from "@/components/layouts/MissionControlLayout";
import {
  AmbientBackdrop,
  Card,
  ConfidenceBadge,
  PageHeader,
  StatusChip,
} from "@/components/mission/primitives";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";
import { Plus, Check, Circle, Sparkles } from "lucide-react";

export const Route = createFileRoute("/campaigns")({
  head: () => ({ meta: [{ title: "Campaigns — Adora" }] }),
  component: CampaignsPage,
});

type Platform = "meta" | "google";

interface Row {
  platform: Platform;
  name: string;
  budget: string;
  spend: string;
  ctr: string;
  roas: string;
  status: "Live" | "Learning" | "Paused";
}

const ALL_ROWS: Row[] = [
  { platform: "meta",   name: "Summer Sale — Broad",       budget: "₹4,000/d", spend: "₹3,120", ctr: "1.8%", roas: "4.1×", status: "Live" },
  { platform: "meta",   name: "Retargeting — 30d",         budget: "₹1,500/d", spend: "₹1,480", ctr: "3.4%", roas: "6.2×", status: "Live" },
  { platform: "meta",   name: "Lookalike 3% India",        budget: "₹1,200/d", spend: "₹0",     ctr: "—",    roas: "—",    status: "Paused" },
  { platform: "meta",   name: "New Collection",            budget: "₹2,000/d", spend: "₹210",   ctr: "0.9%", roas: "1.4×", status: "Learning" },
  { platform: "google", name: "Brand Search",              budget: "₹800/d",   spend: "₹640",   ctr: "9.8%", roas: "5.8×", status: "Live" },
  { platform: "google", name: "SPF Non-Brand",             budget: "₹600/d",   spend: "₹520",   ctr: "2.1%", roas: "2.3×", status: "Live" },
];

function CampaignsPage() {
  const [platform, setPlatform] = useState<Platform | "all">("all");
  const rows = ALL_ROWS.filter((r) => platform === "all" || r.platform === platform);

  return (
    <MissionControlLayout title="Campaigns">
      <div className="relative mx-auto max-w-6xl">
        <AmbientBackdrop />

        <PageHeader
          eyebrow="Campaigns"
          title={
            <>
              <span className="text-gradient-soft">Every campaign, one</span>{" "}
              <span className="italic text-gradient-accent">command center.</span>
            </>
          }
          subtitle="Meta Ads and Google Ads, side by side. Adora is optimizing in the background — you approve the big moves."
          actions={
            <button className="btn-lift inline-flex items-center gap-2 rounded-full bg-gradient-to-b from-primary-glow to-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow-[0_0_40px_-14px_oklch(0.62_0.24_25_/_75%)]">
              <Plus className="h-3.5 w-3.5" /> New campaign
            </button>
          }
        />

        {/* Platform selector */}
        <div className="mb-6 flex items-center gap-2">
          <PlatformTab active={platform === "all"} onClick={() => setPlatform("all")}>
            All
          </PlatformTab>
          <PlatformTab active={platform === "meta"} onClick={() => setPlatform("meta")}>
            <MetaLogo className="h-3 w-auto" /> Meta
          </PlatformTab>
          <PlatformTab active={platform === "google"} onClick={() => setPlatform("google")}>
            <GoogleLogo className="h-3.5 w-3.5" /> Google
          </PlatformTab>
        </div>

        <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
          {/* Table */}
          <Card className="overflow-hidden p-0">
            <div className="grid grid-cols-12 gap-3 border-b border-white/5 px-6 py-3 text-[10px] uppercase tracking-[0.22em] text-foreground/40 md:px-8">
              <div className="col-span-5">Campaign</div>
              <div className="col-span-2">Budget</div>
              <div className="col-span-1">Spend</div>
              <div className="col-span-1">CTR</div>
              <div className="col-span-1">ROAS</div>
              <div className="col-span-2 text-right">Status</div>
            </div>
            <div className="divide-y divide-white/5">
              {rows.map((r) => (
                <div
                  key={r.name}
                  className="grid grid-cols-12 items-center gap-3 px-6 py-4 text-sm transition-colors hover:bg-white/[0.02] md:px-8"
                >
                  <div className="col-span-5 flex items-center gap-3">
                    <div className="flex h-7 w-7 items-center justify-center rounded-md border border-white/10 bg-white/[0.03]">
                      {r.platform === "meta" ? <MetaLogo className="h-2.5 w-auto" /> : <GoogleLogo className="h-3 w-3" />}
                    </div>
                    <span className="truncate font-medium text-foreground/90">{r.name}</span>
                  </div>
                  <div className="col-span-2 text-foreground/60">{r.budget}</div>
                  <div className="col-span-1 tabular-nums text-foreground/60">{r.spend}</div>
                  <div className="col-span-1 tabular-nums text-foreground/60">{r.ctr}</div>
                  <div
                    className={`col-span-1 tabular-nums ${
                      r.roas === "—" ? "text-foreground/40" : parseFloat(r.roas) >= 3 ? "text-emerald-300/90" : "text-amber-300/90"
                    }`}
                  >
                    {r.roas}
                  </div>
                  <div className="col-span-2 flex justify-end">
                    <StatusChip
                      label={r.status}
                      tone={r.status === "Live" ? "success" : r.status === "Paused" ? "muted" : "warn"}
                    />
                  </div>
                </div>
              ))}
              {rows.length === 0 && (
                <div className="px-8 py-16 text-center text-sm text-foreground/50">
                  No campaigns for this platform yet.
                </div>
              )}
            </div>
          </Card>

          {/* AI Recommendation rail */}
          <div className="space-y-6">
            <Card glow className="p-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-[11px] uppercase tracking-[0.22em] text-primary-glow">
                  <Sparkles className="h-3.5 w-3.5" /> AI Recommendation
                </div>
                <ConfidenceBadge value={93} />
              </div>
              <p className="mt-4 text-[14px] leading-[1.55] text-foreground/80">
                Increase <span className="font-medium">Summer Sale — Broad</span> by ₹2,000/day.
                Reallocate from paused Lookalike 3%.
              </p>
              <div className="mt-3 text-xs text-foreground/55">Expected ROAS +18%</div>
              <div className="mt-5 flex items-center gap-2">
                <button className="btn-lift flex-1 inline-flex items-center justify-center gap-2 rounded-full bg-gradient-to-b from-primary-glow to-primary px-4 py-2 text-sm font-medium text-primary-foreground shadow-[0_0_30px_-12px_oklch(0.62_0.24_25_/_75%)]">
                  <Check className="h-3.5 w-3.5" /> Approve
                </button>
                <button className="rounded-full border border-white/15 bg-white/[0.03] px-3 py-2 text-sm text-foreground/70 hover:bg-white/[0.06]">
                  Skip
                </button>
              </div>
            </Card>

            {/* Recent activity */}
            <Card className="p-6">
              <div className="text-[11px] uppercase tracking-[0.22em] text-foreground/45">
                Recent Activity
              </div>
              <ol className="relative mt-5 space-y-4 border-l border-white/10 pl-5">
                {[
                  { t: "2m",  what: "Paused Lookalike 3% India" },
                  { t: "18m", what: "Rotated creative on Retargeting — 30d" },
                  { t: "1h",  what: "Shifted ₹500 to Brand Search" },
                  { t: "4h",  what: "Detected CTR drop on SPF Non-Brand" },
                  { t: "1d",  what: "Launched New Collection ad set" },
                ].map((it, i) => (
                  <li key={i} className="relative">
                    <span className="absolute -left-[24px] top-1 flex h-3 w-3 items-center justify-center rounded-full bg-background ring-2 ring-white/20">
                      <Circle className="h-1 w-1 fill-foreground/70 text-foreground/70" />
                    </span>
                    <div className="flex items-baseline justify-between gap-3">
                      <span className="text-[13px] text-foreground/85">{it.what}</span>
                      <span className="shrink-0 font-mono text-[11px] text-foreground/40">{it.t}</span>
                    </div>
                  </li>
                ))}
              </ol>
            </Card>
          </div>
        </div>
      </div>
    </MissionControlLayout>
  );
}

function PlatformTab({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      className={`inline-flex items-center gap-2 rounded-full border px-4 py-2 text-sm transition-colors ${
        active
          ? "border-primary/40 bg-primary/10 text-primary-glow"
          : "border-white/10 bg-white/[0.02] text-foreground/70 hover:bg-white/[0.05]"
      }`}
    >
      {children}
    </button>
  );
}
