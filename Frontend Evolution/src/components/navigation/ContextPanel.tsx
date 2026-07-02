import { Sparkles } from "lucide-react";

export function ContextPanel() {
  return (
    <aside className="w-80 shrink-0 border-l bg-background/50 p-6">
      <div className="mb-4 flex items-center gap-2 text-sm font-medium">
        <Sparkles className="h-4 w-4" /> Adora Context
      </div>
      <p className="text-sm text-muted-foreground">
        AI assistant panel — future sprints will surface live reasoning, decisions, and
        recommendations here.
      </p>
    </aside>
  );
}
