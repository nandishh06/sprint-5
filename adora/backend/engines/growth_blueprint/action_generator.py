"""
Action Generator — Generates phased, actionable steps from business context.

Creates concrete action items tailored to the business profile, data gaps,
maturity level, and recommended platforms. Each action includes effort
estimate, priority, and dependency ordering.
"""

from typing import List, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
)
from ...schemas.blueprint import (
    BlueprintAction,
    BlueprintMilestone,
    BlueprintPhase,
    PlatformRecommendation,
)
from ...core.marketing_knowledge import MarketingKnowledge


class ActionGenerator:
    """
    Generates phased action plans for growth blueprints.

    Actions are organized into 4 phases: Foundation, Launch, Scale, Optimize.
    Each phase adapts to the business's maturity level and data completeness.
    """

    def __init__(self, knowledge: Optional[MarketingKnowledge] = None):
        self.knowledge = knowledge or MarketingKnowledge()

    def generate_phases(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        platforms: List[PlatformRecommendation],
    ) -> List[BlueprintPhase]:
        """Generate complete phased action plan."""
        schedule = self.knowledge.get_phase_schedule(maturity.level)
        phases: List[BlueprintPhase] = []

        phases.append(self._foundation_phase(profile, dna, maturity, platforms, schedule))
        phases.append(self._launch_phase(profile, dna, maturity, platforms, schedule))
        phases.append(self._scale_phase(profile, dna, maturity, schedule))
        phases.append(self._optimize_phase(profile, dna, maturity, schedule))

        return phases

    def _foundation_phase(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        platforms: List[PlatformRecommendation],
        schedule: dict,
    ) -> BlueprintPhase:
        """Phase 1: Foundation & Setup."""
        weeks = schedule.get("foundation", (1, 2))
        actions: List[BlueprintAction] = []
        milestones: List[BlueprintMilestone] = []
        order = 0

        # Website setup if missing
        if not profile.website:
            actions.append(BlueprintAction(
                title="Build or optimize website",
                description="Ensure website has clear value proposition, fast load times, and mobile optimization. Add conversion tracking.",
                action_type="setup", priority=1, order=order,
                estimated_effort="days", depends_on=[],
            ))
            order += 1

        # Social media setup if missing
        if not profile.social_media and platforms:
            primary = platforms[0].platform
            actions.append(BlueprintAction(
                title=f"Set up {primary.capitalize()} business profile",
                description=f"Create or optimize {primary} business account. Complete profile, add contact info, and set up business manager.",
                action_type="setup", priority=1, order=order,
                estimated_effort="hours",
                depends_on=[0] if not profile.website else [],
            ))
            order += 1

        # Tracking setup
        tracking_idx = order
        actions.append(BlueprintAction(
            title="Set up conversion tracking",
            description="Install platform pixel/API, configure event tracking for key actions (purchase, lead, add-to-cart). Essential for performance measurement.",
            action_type="setup", priority=1, order=order,
            estimated_effort="hours", depends_on=[],
        ))
        order += 1

        # Audience research
        actions.append(BlueprintAction(
            title="Define target audience segments",
            description=f"Create detailed audience segments based on: {dna.target_market}. Build lookalike seed audiences from customer data.",
            action_type="create", priority=2, order=order,
            estimated_effort="hours", depends_on=[],
        ))
        order += 1

        # Creative setup
        actions.append(BlueprintAction(
            title="Create initial creative assets",
            description=f"Develop 3-5 creative concepts aligned with {dna.brand_voice} brand voice. Include static images, video, and copy variations.",
            action_type="create", priority=2, order=order,
            estimated_effort="days", depends_on=[tracking_idx],
        ))
        order += 1

        # Google Ads setup if recommended
        for rec in platforms[:2]:
            if rec.platform == "google":
                actions.append(BlueprintAction(
                    title="Set up Google Ads account",
                    description="Create Google Ads account, set up billing, configure conversion tracking, and link Google Analytics.",
                    action_type="setup", priority=2, order=order,
                    estimated_effort="hours", depends_on=[tracking_idx],
                ))
                order += 1

        milestones.append(BlueprintMilestone(
            title="Tracking active", target_week=weeks[0],
            description="Conversion tracking is installed and verified on all channels",
            metric_target="CVR", metric_value="Baseline established",
        ))
        milestones.append(BlueprintMilestone(
            title="Creative library ready", target_week=weeks[1],
            description="Initial creative assets are produced and approved",
            metric_target="Creative count", metric_value="3-5 assets",
        ))

        return BlueprintPhase(
            name="Foundation & Setup",
            week_start=weeks[0], week_end=weeks[1],
            objective="Establish technical infrastructure, tracking, and creative foundation",
            actions=actions, milestones=milestones,
        )

    def _launch_phase(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        platforms: List[PlatformRecommendation],
        schedule: dict,
    ) -> BlueprintPhase:
        """Phase 2: Launch & Initial Campaigns."""
        weeks = schedule.get("launch", (3, 6))
        actions: List[BlueprintAction] = []
        milestones: List[BlueprintMilestone] = []
        order = 0

        if platforms:
            primary = platforms[0]
            actions.append(BlueprintAction(
                title=f"Launch {primary.platform.capitalize()} awareness campaign",
                description=f"Create first campaign with {primary.suggested_objective} objective. Start at minimum daily budget. Use broad targeting initially.",
                action_type="create", priority=1, order=order,
                estimated_effort="hours", depends_on=[],
            ))
            order += 1

            # Retargeting
            actions.append(BlueprintAction(
                title="Set up retargeting audience",
                description="Build website visitor retargeting audience (30-day window). Create retargeting campaign with tailored messaging.",
                action_type="create", priority=2, order=order,
                estimated_effort="hours", depends_on=[order - 1],
            ))
            order += 1

            # Secondary platform
            if len(platforms) > 1:
                secondary = platforms[1]
                actions.append(BlueprintAction(
                    title=f"Set up {secondary.platform.capitalize()} presence",
                    description=f"Create {secondary.platform} business account and launch initial campaign with {secondary.suggested_objective} objective.",
                    action_type="create", priority=3, order=order,
                    estimated_effort="hours", depends_on=[order - 2],
                ))
                order += 1

        # A/B testing
        actions.append(BlueprintAction(
            title="Start A/B testing creative",
            description="Run creative split tests: test imagery vs video, different copy angles, and CTAs. Let tests run until statistically significant.",
            action_type="optimize", priority=3, order=order,
            estimated_effort="minutes", depends_on=[order - 1] if order > 0 else [],
        ))
        order += 1

        # Weekly monitoring
        actions.append(BlueprintAction(
            title="Establish weekly performance review",
            description="Set up dashboard and weekly review cadence. Monitor CTR, CPA, ROAS. Document learnings and adjust targeting.",
            action_type="monitor", priority=2, order=order,
            estimated_effort="minutes", depends_on=[order - 1] if order > 0 else [],
        ))

        milestones.append(BlueprintMilestone(
            title="First campaign live", target_week=weeks[0],
            description="Primary platform campaign is active and delivering impressions",
            metric_target="Impressions", metric_value="1,000+",
        ))
        milestones.append(BlueprintMilestone(
            title="Retargeting active", target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 1,
            description="Retargeting campaign is running with 30-day audience window",
            metric_target="CTR", metric_value="> 1.5x prospecting CTR",
        ))

        return BlueprintPhase(
            name="Launch & Initial Campaigns",
            week_start=weeks[0], week_end=weeks[1],
            objective="Launch campaigns on primary platforms, establish retargeting, begin optimization",
            actions=actions, milestones=milestones,
        )

    def _scale_phase(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        schedule: dict,
    ) -> BlueprintPhase:
        """Phase 3: Scale & Expand."""
        weeks = schedule.get("scale", (7, 10))
        actions: List[BlueprintAction] = []
        milestones: List[BlueprintMilestone] = []
        order = 0

        actions.append(BlueprintAction(
            title="Scale winning campaigns",
            description="Gradually increase budget on campaigns with ROAS > 2.5. Increase by 20-30% every 3-4 days while monitoring CPA.",
            action_type="optimize", priority=1, order=order,
            estimated_effort="minutes", depends_on=[],
        ))
        prev_idx = order
        order += 1

        actions.append(BlueprintAction(
            title="Expand to lookalike audiences",
            description="Create 1-3% lookalike audiences from customer data. Test against interest-based targeting.",
            action_type="create", priority=2, order=order,
            estimated_effort="hours", depends_on=[prev_idx],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Produce next creative batch",
            description="Based on A/B test results, produce 5-10 new creative variations. Double down on winning angles.",
            action_type="create", priority=2, order=order,
            estimated_effort="days", depends_on=[order - 1],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Implement advanced audience strategies",
            description="Set up layered targeting (interests + behaviors), exclusion audiences, and dayparting.",
            action_type="optimize", priority=3, order=order,
            estimated_effort="hours", depends_on=[order - 1],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Scale secondary platform",
            description="Apply learnings from primary platform to secondary. Increase budget allocation if ROAS targets met.",
            action_type="optimize", priority=3, order=order,
            estimated_effort="hours", depends_on=[order - 2],
        ))

        milestones.append(BlueprintMilestone(
            title="Consistent conversions", target_week=weeks[0],
            description="Primary campaign generating consistent daily conversions at target CPA",
            metric_target="CPA", metric_value="At or below target",
        ))
        milestones.append(BlueprintMilestone(
            title="Multi-platform active", target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 2,
            description="At least 2 platforms delivering > 1.5x ROAS",
            metric_target="ROAS", metric_value="> 1.5 on 2+ platforms",
        ))

        return BlueprintPhase(
            name="Scale & Expand",
            week_start=weeks[0], week_end=weeks[1],
            objective="Scale proven channels, expand to lookalike audiences, diversify creative",
            actions=actions, milestones=milestones,
        )

    def _optimize_phase(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        schedule: dict,
    ) -> BlueprintPhase:
        """Phase 4: Optimize & Diversify."""
        weeks = schedule.get("optimize", (11, 12))
        actions: List[BlueprintAction] = []
        milestones: List[BlueprintMilestone] = []
        order = 0

        actions.append(BlueprintAction(
            title="Implement full-funnel strategy",
            description="Structure campaigns into awareness, consideration, and conversion layers. Budget: Top 30%, Middle 30%, Bottom 40%.",
            action_type="optimize", priority=1, order=order,
            estimated_effort="hours", depends_on=[],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Creative refresh cycle",
            description="Retire underperforming creatives. Refresh ad fatigue (frequency > 3). Produce seasonal content.",
            action_type="create", priority=2, order=order,
            estimated_effort="days", depends_on=[order - 1],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Set up automated rules",
            description="Configure automated bid adjustments, budget reallocation, and creative rotation.",
            action_type="setup", priority=2, order=order,
            estimated_effort="hours", depends_on=[order - 2],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Test new channels and formats",
            description="Allocate 10-15% budget to experimental channels: UGC, influencer collabs, interactive ads.",
            action_type="learn", priority=3, order=order,
            estimated_effort="hours", depends_on=[order - 3],
        ))
        order += 1

        actions.append(BlueprintAction(
            title="Build performance reporting dashboard",
            description="Create comprehensive dashboard tracking all KPIs across platforms with trend analysis.",
            action_type="setup", priority=3, order=order,
            estimated_effort="hours", depends_on=[order - 4],
        ))

        milestones.append(BlueprintMilestone(
            title="Full funnel structure", target_week=weeks[0],
            description="Campaigns structured across full funnel with clear budget allocation",
            metric_target="Funnel CPA", metric_value="Top > Middle > Bottom efficiency",
        ))
        milestones.append(BlueprintMilestone(
            title="Scalable system", target_week=weeks[1] if len(weeks) > 1 else weeks[0] + 1,
            description="Automated rules and dashboards operational",
            metric_target="Management time", metric_value="< 2 hours/day",
        ))

        return BlueprintPhase(
            name="Optimize & Diversify",
            week_start=weeks[0], week_end=weeks[1],
            objective="Full-funnel optimization, automation, creative refresh, and channel expansion",
            actions=actions, milestones=milestones,
        )
