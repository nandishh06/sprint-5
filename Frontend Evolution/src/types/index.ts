// Type contracts mirroring backend models. Extend as backend contracts firm up.

export type ID = string;

export interface Workspace {
  id: ID;
  name: string;
  slug: string;
}

export interface User {
  id: ID;
  email: string;
  name?: string;
  avatarUrl?: string;
}

// ── Business ──────────────────────────────────────────────────────────────
export interface BusinessProfile {
  id: ID;
  name: string;
  industry: string;
  website?: string;
  description?: string;
  createdAt: string;
}

export interface BusinessDNA {
  positioning: string;
  differentiators: string[];
  valueProps: string[];
  archetype?: string;
}

export interface Audience {
  segments: AudienceSegment[];
}

export interface AudienceSegment {
  id: ID;
  label: string;
  demographics?: string;
  psychographics?: string;
  intent?: string;
}

export interface BusinessMaturity {
  stage: "seed" | "growth" | "scale" | "enterprise";
  score: number; // 0-100
}

export interface GrowthScore {
  overall: number;
  breakdown: { label: string; value: number }[];
}

export interface Business {
  profile: BusinessProfile;
  dna: BusinessDNA;
  audience: Audience;
  maturity: BusinessMaturity;
  growthScore: GrowthScore;
  brandVoice?: { tone: string; guidelines: string[] };
  decisionConfidence?: number;
}

// ── Blueprint ─────────────────────────────────────────────────────────────
export interface PlatformRecommendation {
  platform: "meta" | "google" | "tiktok" | "linkedin" | "youtube" | string;
  score: number;
  reasons: string[];
  budgetShare: number; // 0-1
}

export interface BudgetAllocation {
  total: number;
  currency: string;
  breakdown: { platform: string; amount: number; share: number }[];
}

export interface Milestone {
  id: ID;
  phase: string; // e.g. "Days 1-30"
  title: string;
  description: string;
  order: number;
}

export interface Risk {
  id: ID;
  title: string;
  severity: "low" | "medium" | "high";
  mitigation?: string;
}

export interface Outcome {
  id: ID;
  metric: string;
  target: string;
  timeframe: string;
}

export interface ActionItem {
  id: ID;
  title: string;
  description?: string;
  priority: "low" | "medium" | "high";
  done?: boolean;
}

export interface GrowthBlueprint {
  id: ID;
  summary: string;
  platforms: PlatformRecommendation[];
  budget: BudgetAllocation;
  roadmap: Milestone[];
  milestones: Milestone[];
  risks: Risk[];
  outcomes: Outcome[];
  nextActions: ActionItem[];
  generatedAt: string;
}

// ── Campaign ──────────────────────────────────────────────────────────────
export type CampaignStatus = "draft" | "queued" | "live" | "paused" | "archived";

export interface Campaign {
  id: ID;
  name: string;
  platform: string;
  status: CampaignStatus;
  budget?: number;
  createdAt: string;
}

// ── AI ────────────────────────────────────────────────────────────────────
export interface ThinkingStep {
  id: ID;
  label: string;
  status: "pending" | "active" | "done";
}

export interface Recommendation {
  id: ID;
  title: string;
  reasoning: string[];
  confidence: number; // 0-100
}
