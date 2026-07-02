"""
Milestone Builder — Creates phased milestones for growth blueprints.

Uses MarketingKnowledge for phase schedules and maturity templates.
Each milestone has clear, measurable targets tied to business goals.
"""

from typing import List, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
)
from ...schemas.blueprint import BlueprintMilestone, PlatformRecommendation
from ...core.marketing_knowledge import MarketingKnowledge


class MilestoneBuilder:
    """
    Builds milestones for each phase of a growth blueprint.

    Milestones are phased by business maturity — earlier-stage businesses
    get more foundational milestones; later-stage get advanced ones.
    """

    def __init__(self, knowledge: Optional[MarketingKnowledge] = None):
        self.knowledge = knowledge or MarketingKnowledge()

    def build(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        platforms: List[PlatformRecommendation],
    ) -> List[BlueprintMilestone]:
        """Build milestones across all blueprint phases."""
        schedule = self.knowledge.get_phase_schedule(maturity.level)
        milestones: List[BlueprintMilestone] = []

        # Foundation phase milestones
        foundation_weeks = schedule.get("foundation", (1, 2))
        milestones.extend(self._foundation_milestones(foundation_weeks, profile))

        # Launch phase milestones
        launch_weeks = schedule.get("launch", (3, 6))
        milestones.extend(self._launch_milestones(launch_weeks, platforms, maturity))

        # Scale phase milestones
        scale_weeks = schedule.get("scale", (7, 10))
        milestones.extend(self._scale_milestones(scale_weeks, dna, maturity))

        # Optimize phase milestones
        optimize_weeks = schedule.get("optimize", (11, 12))
        milestones.extend(self._optimize_milestones(optimize_weeks, maturity))

        return milestones

    def _foundation_milestones(
        self, weeks: tuple, profile: BusinessProfileOutput,
    ) -> List[BlueprintMilestone]:
        """Build foundation phase milestones."""
        return [
            BlueprintMilestone(
                title="Tracking active",
                description="Conversion tracking is installed and verified on all channels",
                target_week=weeks[0],
                metric_target="CVR",
                metric_value="Baseline established",
            ),
            BlueprintMilestone(
                title="Creative library ready",
                description="Initial creative assets are produced and approved",
                target_week=weeks[1],
                metric_target="Creative count",
                metric_value="3-5 assets",
            ),
        ]

    def _launch_milestones(
        self, weeks: tuple, platforms: List[PlatformRecommendation],
        maturity: BusinessMaturityOutput,
    ) -> List[BlueprintMilestone]:
        """Build launch phase milestones."""
        milestones = [
            BlueprintMilestone(
                title="First campaign live",
                description="Primary platform campaign is active and delivering impressions",
                target_week=weeks[0],
                metric_target="Impressions",
                metric_value="1,000+",
            ),
        ]

        if len(platforms) >= 2:
            milestones.append(
                BlueprintMilestone(
                    title="Retargeting active",
                    description="Retargeting campaign is running with 30-day audience window",
                    target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 1,
                    metric_target="CTR",
                    metric_value="> 1.5x prospecting CTR",
                )
            )

        return milestones

    def _scale_milestones(
        self, weeks: tuple, dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
    ) -> List[BlueprintMilestone]:
        """Build scale phase milestones."""
        return [
            BlueprintMilestone(
                title="Consistent conversions",
                description="Primary campaign is generating consistent daily conversions at target CPA",
                target_week=weeks[0],
                metric_target="CPA",
                metric_value="At or below target",
            ),
            BlueprintMilestone(
                title="Multi-platform active",
                description="At least 2 platforms are delivering positive ROAS",
                target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 2,
                metric_target="ROAS",
                metric_value="> 1.5 on 2+ platforms",
            ),
        ]

    def _optimize_milestones(
        self, weeks: tuple, maturity: BusinessMaturityOutput,
    ) -> List[BlueprintMilestone]:
        """Build optimize phase milestones."""
        return [
            BlueprintMilestone(
                title="Full funnel structure",
                description="Campaigns are structured across full funnel with clear budget allocation",
                target_week=weeks[0],
                metric_target="Funnel CPA",
                metric_value="Top > Middle > Bottom efficiency",
            ),
            BlueprintMilestone(
                title="Scalable system",
                description="Automated rules and dashboards are operational",
                target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 1,
                metric_target="Management time",
                metric_value="< 2 hours/day",
            ),
        ]
