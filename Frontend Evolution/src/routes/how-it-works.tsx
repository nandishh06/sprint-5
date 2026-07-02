import { createFileRoute } from "@tanstack/react-router";
import { MarketingLayout } from "@/components/layouts/MarketingLayout";
import { Megaphone } from "lucide-react";
import { MetaLogo, GoogleLogo } from "@/components/brand/BrandLogos";

export const Route = createFileRoute("/how-it-works")({
  head: () => ({
    meta: [
      { title: "How It Works — Adora" },
      {
        name: "description",
        content:
          "Adora studies your business, builds a growth blueprint, and runs Meta & Google Ads end-to-end — in three simple steps.",
      },
      { property: "og:title", content: "How It Works — Adora" },
      {
        property: "og:description",
        content:
          "Adora studies your business, builds a growth blueprint, and runs Meta & Google Ads end-to-end — in three simple steps.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: HowItWorksPage,
});

/* ------------------------------------------------------------------ */
/*  Icons                                                             */
/* ------------------------------------------------------------------ */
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

/* ------------------------------------------------------------------ */
/*  Shared primitives                                                 */
/* ------------------------------------------------------------------ */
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

/* ------------------------------------------------------------------ */
/*  Page                                                              */
/* ------------------------------------------------------------------ */
function HowItWorksPage() {
  const steps = [
    {
      icon: DiscoverIcon,
      title: "Connect Meta & Google",
      copy: "Link your Meta Ads and Google Ads accounts in one click. Adora reads your existing campaigns, pixels and conversions — nothing to set up.",
    },
    {
      icon: Megaphone,
      title: "Adora learns your business",
      copy: "Adora studies your website, products, customers and past ad data to build a living model of your business — the foundation for every decision.",
    },
    {
      icon: GrowIcon,
      title: "Adora launches and optimizes campaigns",
      copy: "Adora recommends what to launch, gets your approval, and then runs and optimizes your ads across Meta and Google — every day, all day.",
    },
  ];

  return (
    <MarketingLayout>
      <section className="mx-auto max-w-6xl px-6 pt-24 pb-16">
        <SectionHeader
          eyebrow="How it works"
          title={
            <span className="text-gradient-soft">
              From idea to customers — in three simple steps.
            </span>
          }
          subtitle="No marketing agency. No complicated setup. Connect your business once, and Adora builds, launches, and continuously improves your Meta Ads and Google Ads to help you get more customers."
        />

        <div className="relative mt-20 grid gap-5 md:grid-cols-3">
          <div className="pointer-events-none absolute left-8 right-8 top-14 -z-0 hidden h-px bg-gradient-to-r from-transparent via-white/15 to-transparent md:block" />
          {steps.map((s, i) => (
            <div key={s.title} className="card-surface relative p-8">
              <div className="flex items-center justify-between">
                {i === 1 ? (
                  <div className="flex h-11 items-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-3">
                    <MetaLogo className="h-3.5 w-auto opacity-90" />
                    <span className="h-3 w-px bg-white/10" />
                    <GoogleLogo className="h-3.5 w-3.5" />
                  </div>
                ) : (
                  <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-white/10 bg-white/[0.03]">
                    <s.icon className="h-4.5 w-4.5 text-foreground/80" strokeWidth={1.5} />
                  </div>
                )}
                <span className="text-[11px] font-mono tracking-wider text-foreground/30">0{i + 1}</span>
              </div>
              <h3 className="mt-10 text-xl font-medium tracking-tight">{s.title}</h3>
              <p className="mt-2 text-[13px] leading-[1.6] text-foreground/55">{s.copy}</p>
            </div>
          ))}
        </div>

        {/* Stats ribbon */}
        <div className="card-surface relative mt-10 overflow-hidden p-10">
          <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_center,oklch(0.55_0.22_285_/_10%),transparent_70%)]" />
          <div className="relative grid grid-cols-2 gap-8 md:grid-cols-4">
            {[
              { title: "Meta Ads", label: "Professional AI Campaign Management", logo: "meta" as const },
              { title: "Google Ads", label: "Search Campaign Optimization", logo: "google" as const },
              { title: "24/7 AI Optimization", label: "Continuous Performance Improvements" },
              { title: "Built for D2C", label: "No Marketing Team Required" },
            ].map((k) => (
              <div key={k.title} className="text-center">
                <div className="flex items-center justify-center gap-2">
                  {k.logo === "meta" && <MetaLogo className="h-5 w-auto md:h-6" />}
                  {k.logo === "google" && <GoogleLogo className="h-5 w-5 md:h-6 md:w-6" />}
                  <div className="text-2xl font-medium tracking-tight text-gradient-soft md:text-3xl">
                    {k.title}
                  </div>
                </div>
                <div className="mt-3 text-[11px] uppercase tracking-[0.18em] text-foreground/40">
                  {k.label}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </MarketingLayout>
  );
}
