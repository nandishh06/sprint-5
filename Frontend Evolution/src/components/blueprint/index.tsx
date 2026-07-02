import { SectionCard } from "@/components/shared/SectionCard";
export function BlueprintOverview() {
  return <SectionCard title="Executive Summary" description="What Adora recommends and why." />;
}
export function PlatformRecommendationCard() {
  return <SectionCard title="Recommended Platforms" description="Ranked by fit and expected ROI." />;
}
export function BudgetAllocationCard() {
  return <SectionCard title="Budget Allocation" description="Where the money should go." />;
}
export function MilestoneTimeline() {
  return <SectionCard title="90 Day Roadmap" description="Phased milestones." />;
}
export function RiskCard() {
  return <SectionCard title="Risks" description="What to watch for." />;
}
export function OutcomeCard() {
  return <SectionCard title="Expected Outcomes" description="Targets by timeframe." />;
}
export function ActionCard() {
  return <SectionCard title="Next Actions" description="What to do this week." />;
}
