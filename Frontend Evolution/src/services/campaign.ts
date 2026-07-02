import type { Campaign } from "@/types";
import { apiFetch } from "./api";

export const campaignService = {
  list: (workspaceId: string) => apiFetch<Campaign[]>(`/workspaces/${workspaceId}/campaigns`),
};
