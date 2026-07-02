import { Bell, PanelRightOpen, Search, PanelLeft } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useUIStore } from "@/store";

export function TopNav({ title }: { title?: string }) {
  const toggleSidebar = useUIStore((s) => s.toggleSidebar);
  const toggleContext = useUIStore((s) => s.toggleContextPanel);

  return (
    <header className="flex h-14 items-center gap-4 border-b bg-background px-4">
      <Button variant="ghost" size="icon" onClick={toggleSidebar}>
        <PanelLeft className="h-4 w-4" />
      </Button>
      {title && <span className="text-sm font-medium">{title}</span>}
      <div className="relative ml-auto w-72">
        <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
        <Input placeholder="Search Adora..." className="pl-8" />
      </div>
      <div className="flex items-center gap-2 rounded-full border px-2.5 py-1 text-xs text-muted-foreground">
        <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
        AI online
      </div>
      <Button variant="ghost" size="icon">
        <Bell className="h-4 w-4" />
      </Button>
      <Button variant="ghost" size="icon" onClick={toggleContext}>
        <PanelRightOpen className="h-4 w-4" />
      </Button>
      <div className="h-8 w-8 rounded-full bg-muted" />
    </header>
  );
}
