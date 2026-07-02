import type { ReactNode } from "react";
import { Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

/* ------------------------------------------------------------------ */
/*  Shared ambient backdrop used across every Mission Control page.   */
/* ------------------------------------------------------------------ */
export function AmbientBackdrop() {
  const nodes = [
    { x: 15, y: 22 }, { x: 48, y: 12 }, { x: 84, y: 28 },
    { x: 26, y: 58 }, { x: 74, y: 52 }, { x: 52, y: 76 },
    { x: 10, y: 82 }, { x: 90, y: 78 },
  ];
  return (
    <div aria-hidden className="pointer-events-none absolute inset-0 -z-10 overflow-hidden">
      <div className="absolute -top-32 left-1/3 h-[500px] w-[700px] bg-[radial-gradient(ellipse_at_center,oklch(0.55_0.22_285_/_10%),transparent_70%)]" />
      <div className="absolute -bottom-40 right-0 h-[420px] w-[600px] bg-[radial-gradient(ellipse_at_center,oklch(0.62_0.24_25_/_6%),transparent_70%)]" />
      <svg
        className="absolute inset-0 h-full w-full opacity-[0.04]"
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
              strokeWidth="0.1"
            />
          )),
        )}
        {nodes.map((n, i) => (
          <circle key={`n-${i}`} cx={n.x} cy={n.y} r="0.3" fill="oklch(0.85 0.02 250)" />
        ))}
      </svg>
    </div>
  );
}

/* ------------------------------------------------------------------ */
/*  Small building blocks                                             */
/* ------------------------------------------------------------------ */
export function LivePulse({ tone = "emerald" }: { tone?: "emerald" | "primary" | "sky" }) {
  const cls =
    tone === "emerald" ? "bg-emerald-400" : tone === "primary" ? "bg-primary" : "bg-sky-400";
  return (
    <span className="relative inline-flex h-2 w-2">
      <span className={`absolute inset-0 rounded-full ${cls} opacity-70`} />
      <span className={`absolute inset-0 animate-ping rounded-full ${cls} opacity-50`} />
    </span>
  );
}

export function ConfidenceBadge({ value }: { value: number }) {
  const tone =
    value >= 85
      ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300/90"
      : value >= 65
      ? "border-sky-400/25 bg-sky-400/10 text-sky-300/90"
      : "border-amber-400/25 bg-amber-400/10 text-amber-300/90";
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-medium tracking-wide ${tone}`}
    >
      <Sparkles className="h-2.5 w-2.5" />
      {value}% confidence
    </span>
  );
}

export function PageHeader({
  eyebrow,
  title,
  subtitle,
  actions,
}: {
  eyebrow?: string;
  title: ReactNode;
  subtitle?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="mb-10 flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
      <div>
        {eyebrow && (
          <div className="mb-3 text-[11px] uppercase tracking-[0.22em] text-foreground/40">
            {eyebrow}
          </div>
        )}
        <h1 className="text-[2rem] font-medium leading-[1.1] tracking-tight md:text-[2.75rem]">
          {title}
        </h1>
        {subtitle && (
          <p className="mt-3 max-w-xl text-[15px] leading-[1.6] text-foreground/55">{subtitle}</p>
        )}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
}

export function Card({
  className,
  children,
  glow,
}: {
  className?: string;
  children: ReactNode;
  glow?: boolean;
}) {
  return (
    <div
      className={cn(
        "card-surface relative p-6 md:p-8",
        glow &&
          "border-primary/30 shadow-[0_30px_80px_-30px_oklch(0.62_0.24_25_/_45%)]",
        className,
      )}
    >
      {glow && (
        <div
          aria-hidden
          className="pointer-events-none absolute -inset-px -z-10 rounded-[inherit] bg-[radial-gradient(ellipse_at_top,oklch(0.62_0.24_25_/_18%),transparent_65%)] blur-2xl"
        />
      )}
      {children}
    </div>
  );
}

export function StatusChip({
  label,
  tone = "muted",
}: {
  label: string;
  tone?: "muted" | "success" | "warn" | "primary";
}) {
  const styles =
    tone === "success"
      ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300"
      : tone === "warn"
      ? "border-amber-400/25 bg-amber-400/10 text-amber-300"
      : tone === "primary"
      ? "border-primary/30 bg-primary/10 text-primary-glow"
      : "border-white/10 bg-white/[0.03] text-foreground/60";
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${styles}`}
    >
      {label}
    </span>
  );
}
