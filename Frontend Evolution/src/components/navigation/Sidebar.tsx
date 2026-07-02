import { Link, useRouterState } from "@tanstack/react-router";
import { Home, Dna, Map, Megaphone, Brain, Settings } from "lucide-react";
import { cn } from "@/lib/utils";
import { useUIStore } from "@/store";
import logoAsset from "@/assets/adora-labs-logo.png.asset.json";

const items = [
  { to: "/dashboard", label: "Home", icon: Home },
  { to: "/business", label: "Business DNA", icon: Dna },
  { to: "/blueprint", label: "Growth Blueprint", icon: Map },
  { to: "/campaigns", label: "Campaigns", icon: Megaphone },
  { to: "/insights", label: "Insights", icon: Brain },
  { to: "/settings", label: "Settings", icon: Settings },
] as const;

export function Sidebar() {
  const collapsed = useUIStore((s) => s.sidebarCollapsed);
  const pathname = useRouterState({ select: (r) => r.location.pathname });

  return (
    <aside
      className={cn(
        "flex h-full flex-col border-r bg-sidebar text-sidebar-foreground transition-all",
        collapsed ? "w-16" : "w-64",
      )}
    >
      <div className="flex h-14 items-center gap-2 px-4 font-semibold">
        <img src={logoAsset.url} alt="Adora" className="h-8 w-auto shrink-0" />
      </div>
      <nav className="flex-1 space-y-1 px-2 py-2">
        {items.map((item) => {
          const active = pathname === item.to || pathname.startsWith(item.to + "/");
          const Icon = item.icon;
          return (
            <Link
              key={item.label}
              to={item.to}
              className={cn(
                "hover-glow-primary flex items-center gap-3 rounded-md border border-transparent px-3 py-2 text-sm",
                active
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-sidebar-foreground/70 hover:text-sidebar-foreground",
              )}
            >
              <Icon className="h-4 w-4 shrink-0" />
              {!collapsed && <span>{item.label}</span>}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
