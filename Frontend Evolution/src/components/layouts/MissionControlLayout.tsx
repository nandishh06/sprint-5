import type { ReactNode } from "react";
import { Sidebar } from "@/components/navigation/Sidebar";
import { TopNav } from "@/components/navigation/TopNav";
import { ContextPanel } from "@/components/navigation/ContextPanel";
import { useUIStore } from "@/store";

interface MissionControlLayoutProps {
  children: ReactNode;
  title?: string;
}

export function MissionControlLayout({ children, title }: MissionControlLayoutProps) {
  const contextOpen = useUIStore((s) => s.contextPanelOpen);
  return (
    <div className="flex h-screen w-full bg-background text-foreground">
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-hidden">
        <TopNav title={title} />
        <div className="flex flex-1 overflow-hidden">
          <main className="flex-1 overflow-y-auto px-8 py-8">{children}</main>
          {contextOpen && <ContextPanel />}
        </div>
      </div>
    </div>
  );
}
