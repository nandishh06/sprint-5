import { Check, Loader2 } from "lucide-react";
import type { ThinkingStep } from "@/types";
import { cn } from "@/lib/utils";

export function ThinkingTimeline({ steps }: { steps: ThinkingStep[] }) {
  return (
    <ol className="space-y-3">
      {steps.map((s) => (
        <li key={s.id} className="flex items-center gap-3 text-sm">
          <span
            className={cn(
              "flex h-6 w-6 items-center justify-center rounded-full border",
              s.status === "done" && "border-emerald-500 bg-emerald-500/10 text-emerald-600",
              s.status === "active" && "border-primary bg-primary/10 text-primary",
              s.status === "pending" && "border-muted text-muted-foreground",
            )}
          >
            {s.status === "done" ? (
              <Check className="h-3.5 w-3.5" />
            ) : s.status === "active" ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <span className="h-1.5 w-1.5 rounded-full bg-current" />
            )}
          </span>
          <span
            className={cn(
              s.status === "pending" ? "text-muted-foreground" : "text-foreground",
            )}
          >
            {s.label}
          </span>
        </li>
      ))}
    </ol>
  );
}

export function ConfidenceMeter({ value, label }: { value: number; label?: string }) {
  return (
    <div className="rounded-lg border p-4">
      <div className="flex items-baseline justify-between">
        <span className="text-xs uppercase tracking-wide text-muted-foreground">
          {label ?? "Confidence"}
        </span>
        <span className="text-2xl font-semibold tabular-nums">{value}%</span>
      </div>
      <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-muted">
        <div
          className="h-full rounded-full bg-primary transition-all"
          style={{ width: `${Math.min(100, Math.max(0, value))}%` }}
        />
      </div>
    </div>
  );
}

export function DecisionExplanation({
  title,
  score,
  reasons,
}: {
  title: string;
  score: number;
  reasons: string[];
}) {
  return (
    <div className="rounded-lg border p-4">
      <div className="flex items-center justify-between">
        <span className="font-medium">{title}</span>
        <span className="text-sm tabular-nums text-muted-foreground">Score {score}</span>
      </div>
      <ul className="mt-3 space-y-1 text-sm text-muted-foreground">
        {reasons.map((r) => (
          <li key={r} className="flex gap-2">
            <span>•</span>
            <span>{r}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function RecommendationCard({
  title,
  body,
}: {
  title: string;
  body: string;
}) {
  return (
    <div className="rounded-lg border bg-card p-4">
      <div className="text-sm font-medium">{title}</div>
      <p className="mt-1 text-sm text-muted-foreground">{body}</p>
    </div>
  );
}

export function ProcessingStatus({ label }: { label: string }) {
  return (
    <div className="inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs text-muted-foreground">
      <Loader2 className="h-3 w-3 animate-spin" />
      {label}
    </div>
  );
}
