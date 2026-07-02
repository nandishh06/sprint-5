import { Sparkles } from "lucide-react";
import type { ReactNode } from "react";
import { Progress } from "@/components/ui/progress";

interface WizardLayoutProps {
  step: number;
  totalSteps: number;
  title: string;
  subtitle?: string;
  children: ReactNode;
}

export function WizardLayout({ step, totalSteps, title, subtitle, children }: WizardLayoutProps) {
  const pct = Math.round((step / totalSteps) * 100);
  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2 text-sm font-semibold">
            <Sparkles className="h-4 w-4" /> Adora
          </div>
          <span className="text-xs text-muted-foreground">
            Step {step} of {totalSteps}
          </span>
        </div>
        <Progress value={pct} className="h-1 rounded-none" />
      </header>
      <main className="mx-auto max-w-3xl px-6 py-14">
        <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
        {subtitle && <p className="mt-2 text-muted-foreground">{subtitle}</p>}
        <div className="mt-10">{children}</div>
      </main>
    </div>
  );
}
