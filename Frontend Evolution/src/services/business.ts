import type { Business } from "@/types";
import { apiFetch } from "./api";

export const businessService = {
  get: (workspaceId: string) => apiFetch<Business>(`/workspaces/${workspaceId}/business`),
  update: (workspaceId: string, patch: Partial<Business>) =>
    apiFetch<Business>(`/workspaces/${workspaceId}/business`, {
      method: "PATCH",
      body: JSON.stringify(patch),
    }),
};
