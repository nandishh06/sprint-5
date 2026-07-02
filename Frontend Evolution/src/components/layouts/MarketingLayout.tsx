import { Link } from "@tanstack/react-router";
// removed ChevronDown; nav items are direct links now
import { useEffect, useState, type ReactNode } from "react";
import adoraLogo from "@/assets/adora-labs-logo.png.asset.json";
import adoraMark from "@/assets/adora-mark-only.png";

function AdoraMark({ className = "h-9 w-auto" }: { className?: string }) {
  return (
    <span className="relative inline-flex items-center">
      <span
        aria-hidden
        className="pointer-events-none absolute inset-0 -z-10 blur-xl opacity-40"
        style={{ background: "radial-gradient(ellipse at center, oklch(0.62 0.24 25 / 55%), transparent 65%)" }}
      />
      <img
        src={adoraLogo.url}
        alt="Adora Labs"
        className={className}
        loading="eager"
        decoding="async"
      />
    </span>
  );
}

const navItems: { label: string; to: "/growth-hub" | "/business" | "/blueprint" | "/campaigns" | "/insights" | "/workspace" | "/settings" }[] = [
  { label: "Product", to: "/growth-hub" },
  { label: "Platform", to: "/business" },
  { label: "Pricing", to: "/settings" },
  { label: "Docs", to: "/blueprint" },
  { label: "Company", to: "/workspace" },
];

export function MarketingLayout({ children }: { children: ReactNode }) {
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <div className="relative min-h-screen overflow-hidden text-foreground">
      {/* Ambient background — soft purple glow up top, subtle grid */}
      <div className="pointer-events-none absolute inset-x-0 top-0 -z-10 h-[1200px] bg-[radial-gradient(ellipse_55%_45%_at_50%_-5%,oklch(0.55_0.22_285_/_28%),transparent_70%)]" />
      <div className="pointer-events-none absolute inset-x-0 top-[400px] -z-10 h-[900px] bg-[radial-gradient(ellipse_45%_35%_at_50%_50%,oklch(0.55_0.20_15_/_10%),transparent_70%)]" />
      <div className="pointer-events-none absolute inset-0 -z-10 bg-[linear-gradient(oklch(1_0_0_/_2.5%)_1px,transparent_1px),linear-gradient(90deg,oklch(1_0_0_/_2.5%)_1px,transparent_1px)] bg-[size:72px_72px] [mask-image:radial-gradient(ellipse_at_top,black,transparent_65%)]" />

      {/* Backlit logo watermark — fixed, whole-page faint shadow of the mark */}
      <div
        aria-hidden
        className="pointer-events-none fixed inset-0 -z-10 flex items-center justify-center"
      >
        <img
          src={adoraMark}
          alt=""
          className="w-[80vmin] max-w-[900px] opacity-[0.035] blur-[2px] select-none"
          style={{ filter: "drop-shadow(0 0 120px oklch(0.62 0.18 245 / 0.35))" }}
        />
      </div>


      <header
        className={`sticky top-4 z-50 mx-auto flex w-full max-w-6xl items-center justify-between px-6 transition-all duration-300 ${
          scrolled ? "top-2" : "top-4"
        }`}
      >
        <Link to="/" className="flex items-center" aria-label="Adora Labs home">
          <AdoraMark className="h-10 w-auto" />
        </Link>

        <nav
          className={`hidden items-center gap-0.5 rounded-full border border-white/10 bg-background/40 px-2 py-1.5 md:flex transition-all duration-300 ${
            scrolled
              ? "backdrop-blur-2xl bg-background/60 shadow-[0_6px_24px_-14px_oklch(0.09_0.02_265_/_70%)]"
              : "backdrop-blur-xl"
          }`}
        >
          {navItems.map((item, i) => (
            <Link
              key={item.label}
              to={item.to}
              className={`nav-item flex items-center gap-1 rounded-full px-4 py-1.5 text-sm text-foreground/70 hover:bg-white/[0.06] hover:text-foreground ${
                i === 0 ? "text-foreground" : ""
              }`}
              activeProps={{ className: "text-foreground bg-white/[0.06]" }}
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            to="/auth"
            className="btn-lift hidden rounded-full border border-white/15 bg-white/5 px-4 py-2 text-sm text-foreground/80 hover:border-white/25 hover:bg-white/10 hover:text-foreground md:inline-flex"
          >
            Sign in
          </Link>
          <Link
            to="/auth"
            className="btn-lift rounded-full bg-gradient-to-b from-primary-glow to-primary px-5 py-2 text-sm font-medium text-primary-foreground shadow-[0_0_30px_-8px_oklch(0.62_0.24_25_/_70%)] hover:brightness-110 hover:shadow-[0_0_40px_-6px_oklch(0.62_0.24_25_/_85%)]"
          >
            Get started
          </Link>
        </div>
      </header>

      <main>{children}</main>

      <SiteFooter />
    </div>
  );
}

type FooterLink = { label: string; to?: "/" | "/how-it-works" | "/growth-hub" | "/business" | "/blueprint" | "/campaigns" | "/insights" | "/workspace" | "/settings" | "/auth"; href?: string };

function SiteFooter() {
  const cols: { title: string; links: FooterLink[] }[] = [
    {
      title: "Product",
      links: [
        { label: "How it works", to: "/how-it-works" },
        { label: "Business Intelligence", to: "/business" },
        { label: "Growth Blueprint", to: "/blueprint" },
        { label: "Campaigns", to: "/campaigns" },
        { label: "Insights", to: "/insights" },
      ],
    },
    {
      title: "Platform",
      links: [
        { label: "Integrations", to: "/settings" },
        { label: "Security", to: "/settings" },
        { label: "Changelog", to: "/insights" },
        { label: "Status", to: "/workspace" },
        { label: "API", to: "/settings" },
      ],
    },
    {
      title: "Company",
      links: [
        { label: "About", to: "/" },
        { label: "Careers", href: "mailto:careers@adoralabs.ai" },
        { label: "Contact", href: "mailto:hello@adoralabs.ai" },
        { label: "Privacy", to: "/" },
        { label: "Terms", to: "/" },
      ],
    },
  ];


  return (
    <footer className="relative mt-32">
      <div className="pointer-events-none absolute inset-x-0 bottom-0 -z-10 h-[500px] bg-[radial-gradient(ellipse_60%_60%_at_50%_100%,oklch(0.55_0.25_25_/_25%),transparent_70%)]" />

      {/* CTA Row */}
      <div className="mx-auto max-w-6xl px-6">
        <div className="card-surface relative overflow-hidden p-10 md:p-14">
          <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-primary/30 blur-3xl" />
          <div className="relative flex flex-col items-start justify-between gap-8 md:flex-row md:items-center">
            <div>
              <h3 className="max-w-lg text-3xl font-medium tracking-tight md:text-4xl">
                Give your business an{" "}
                <span className="bg-gradient-to-b from-primary-glow to-primary bg-clip-text text-transparent">
                  AI growth operator.
                </span>
              </h3>
              <p className="mt-3 max-w-md text-sm text-foreground/60">
                Adora ships blueprints, campaigns, and insights — from day one.
              </p>
            </div>
            <div className="flex items-center gap-3">
              <a href="mailto:sales@adoralabs.ai" className="rounded-full border border-white/20 bg-white/5 px-6 py-3 text-sm font-medium text-foreground transition hover:bg-white/10">
                Talk to sales
              </a>
              <Link
                to="/auth"
                className="rounded-full bg-gradient-to-b from-primary-glow to-primary px-6 py-3 text-sm font-medium text-primary-foreground shadow-[0_0_40px_-10px_oklch(0.62_0.24_25_/_80%)] transition hover:brightness-110"
              >
                Start free
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Divider glow */}
      <div className="mx-auto mt-16 max-w-6xl px-6">
        <div className="relative h-px w-full bg-white/[0.06]">
          <div className="absolute inset-x-0 -top-px h-px bg-gradient-to-r from-transparent via-primary/40 to-transparent blur-[1px]" />
        </div>
      </div>

      {/* Footer grid */}
      <div className="mx-auto grid max-w-6xl gap-14 px-6 py-16 md:grid-cols-6">
        <div className="md:col-span-3">
          <div className="flex items-center">
            <AdoraMark className="h-10 w-auto" />
          </div>
          <p className="mt-5 max-w-sm text-[13.5px] leading-[1.65] text-foreground/60">
            The AI Growth Operating System for modern businesses. Adora studies, plans, and executes — end-to-end.
          </p>

          <div className="mt-6 flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-2.5 py-1 text-[11px] text-emerald-300/90">
              <span className="relative flex h-1.5 w-1.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
                <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-emerald-400" />
              </span>
              All systems normal
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1 text-[11px] text-foreground/60">
              v1.0 · Available now
            </span>
          </div>

          <div className="mt-6 flex items-center gap-2">
            {[
              { l: "GitHub", href: "https://github.com/adoralabs", d: "M12 .5C5.73.5.75 5.48.75 11.75c0 4.94 3.2 9.13 7.64 10.61.56.1.77-.24.77-.54v-1.9c-3.11.68-3.77-1.5-3.77-1.5-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.16 1.72 1.16 1 1.72 2.62 1.22 3.26.93.1-.73.39-1.22.7-1.5-2.48-.28-5.09-1.24-5.09-5.52 0-1.22.44-2.22 1.16-3-.12-.29-.5-1.44.11-3 0 0 .95-.31 3.12 1.15a10.83 10.83 0 0 1 5.68 0c2.17-1.46 3.12-1.15 3.12-1.15.61 1.56.23 2.71.11 3 .72.78 1.16 1.78 1.16 3 0 4.29-2.61 5.24-5.1 5.51.4.35.76 1.03.76 2.08v3.08c0 .3.2.65.78.54 4.44-1.48 7.63-5.67 7.63-10.61C23.25 5.48 18.27.5 12 .5z" },
              { l: "LinkedIn", href: "https://www.linkedin.com/company/adoralabs", d: "M4.98 3.5A2.5 2.5 0 1 1 5 8.5a2.5 2.5 0 0 1-.02-5zM3 9.5h4V21H3V9.5zm7 0h3.8v1.57h.05c.53-1 1.83-2.07 3.77-2.07 4.03 0 4.78 2.65 4.78 6.1V21h-4v-4.9c0-1.17-.02-2.68-1.63-2.68-1.63 0-1.88 1.27-1.88 2.6V21h-4V9.5z" },
              { l: "X", href: "https://x.com/adoralabs", d: "M18.244 2H21l-6.52 7.45L22 22h-6.828l-4.79-6.29L4.8 22H2l7.02-8.02L2 2h6.914l4.33 5.72L18.244 2zm-1.196 18h1.68L7.06 4H5.28l11.768 16z" },
            ].map((s) => (
              <a
                key={s.l}
                href={s.href}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={s.l}
                className="icon-hover inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/10 bg-white/[0.03] text-foreground/60 hover:border-white/20 hover:text-foreground"
              >
                <svg viewBox="0 0 24 24" className="h-4 w-4 fill-current" aria-hidden><path d={s.d} /></svg>
              </a>
            ))}
          </div>
        </div>

        {cols.map((c) => (
          <div key={c.title}>
            <h4 className="text-[11px] font-semibold uppercase tracking-[0.16em] text-foreground/50">
              {c.title}
            </h4>
            <ul className="mt-5 space-y-3 text-[13.5px] text-foreground/70">
              {c.links.map((l) => (
                <li key={l.label}>
                  {l.to ? (
                    <Link to={l.to} className="transition-colors duration-250 hover:text-foreground">
                      {l.label}
                    </Link>
                  ) : (
                    <a href={l.href} className="transition-colors duration-250 hover:text-foreground">
                      {l.label}
                    </a>
                  )}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 border-t border-white/10 px-6 py-6 text-[11.5px] text-foreground/40">
        <span>© {new Date().getFullYear()} Adora Labs — All rights reserved.</span>
        <span className="hidden md:inline">Growth, engineered by intelligence.</span>
        <span>Made with intent.</span>
      </div>
    </footer>
  );
}
