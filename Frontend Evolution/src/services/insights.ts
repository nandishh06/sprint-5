import { apiFetch } from "./api";

export interface DecisionLog {
  id: string;
  timestamp: string;
  title: string;
  summary: string;
  confidence: number;
}

export const insightsService = {
  timeline: (workspaceId: string) =>
    apiFetch<DecisionLog[]>(`/workspaces/${workspaceId}/insights/timeline`),
};
