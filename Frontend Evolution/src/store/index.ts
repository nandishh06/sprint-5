import { create } from "zustand";
import type { User, Workspace, Business, GrowthBlueprint } from "@/types";

interface AuthState {
  user: User | null;
  setUser: (u: User | null) => void;
}
export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  setUser: (user) => set({ user }),
}));

interface WorkspaceState {
  current: Workspace | null;
  list: Workspace[];
  setCurrent: (w: Workspace | null) => void;
  setList: (l: Workspace[]) => void;
}
export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  current: null,
  list: [],
  setCurrent: (current) => set({ current }),
  setList: (list) => set({ list }),
}));

interface BusinessState {
  business: Business | null;
  setBusiness: (b: Business | null) => void;
}
export const useBusinessStore = create<BusinessState>((set) => ({
  business: null,
  setBusiness: (business) => set({ business }),
}));

interface BlueprintState {
  blueprint: GrowthBlueprint | null;
  setBlueprint: (b: GrowthBlueprint | null) => void;
}
export const useBlueprintStore = create<BlueprintState>((set) => ({
  blueprint: null,
  setBlueprint: (blueprint) => set({ blueprint }),
}));

interface UIState {
  sidebarCollapsed: boolean;
  toggleSidebar: () => void;
  contextPanelOpen: boolean;
  toggleContextPanel: () => void;
}
export const useUIStore = create<UIState>((set) => ({
  sidebarCollapsed: false,
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
  contextPanelOpen: false,
  toggleContextPanel: () => set((s) => ({ contextPanelOpen: !s.contextPanelOpen })),
}));
