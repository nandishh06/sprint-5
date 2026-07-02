import type { GrowthBlueprint } from "@/types";
import { apiFetch } from "./api";

export const blueprintService = {
  get: (workspaceId: string) => apiFetch<GrowthBlueprint>(`/workspaces/${workspaceId}/blueprint`),
  regenerate: (workspaceId: string) =>
    apiFetch<GrowthBlueprint>(`/workspaces/${workspaceId}/blueprint/regenerate`, {
      method: "POST",
    }),
};
