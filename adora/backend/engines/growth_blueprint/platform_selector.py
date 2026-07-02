"""
Platform Selector — Multi-dimensional platform evaluation.

Uses the Decision Engine for multi-factor scoring, weighted ranking,
confidence calculation, and explanation generation.

Evaluates platforms across:
  - Industry fit
  - Growth goal alignment
  - Budget fit
  - Marketing maturity fit
  - Target audience fit
  - Benchmark confidence
"""

from typing import Dict, List, Optional

from ...schemas.onboarding import OnboardingResponse
from ...schemas.blueprint import PlatformRecommendation
from ...core.marketing_knowledge import MarketingKnowledge
from ...core.decision_engine import DecisionEngine, CriterionDef


class PlatformSelector:
    """
    Evaluates and ranks advertising platforms for a business.

    Defines scoring criteria and delegates to DecisionEngine for
    evaluation, ranking, and explanation generation.
    """

    def __init__(
        self,
        knowledge: Optional[MarketingKnowledge] = None,
        decision_engine: Optional[DecisionEngine] = None,
    ):
        self.knowledge = knowledge or MarketingKnowledge()
        self.de = decision_engine or DecisionEngine()

    def select(self, bi_result: OnboardingResponse) -> List[PlatformRecommendation]:
        """Evaluate and rank platforms using the Decision Engine."""
        profile = bi_result.business_profile
        dna = bi_result.business_dna
        maturity = bi_result.business_maturity
        industry = profile.industry

        # Build the context passed to all scorer functions
        context = {
            "profile": profile,
            "dna": dna,
            "maturity": maturity,
            "industry": industry,
            "knowledge": self.knowledge,
        }

        # Get platform options from knowledge
        rankings = self.knowledge.get_industry_rankings(industry)
        options = [
            {
                "name": r["platform"],
                "objective": r.get("objective", "awareness"),
                "effort": r.get("effort", "medium"),
                "budget_share": r.get("share", "25-30%"),
                "_rank_index": i,
            }
            for i, r in enumerate(rankings)
        ]

        # Define scoring criteria with weights and scorer functions
        criteria = self._build_criteria()

        # Evaluate using Decision Engine
        result = self.de.evaluate(
            decision_type="platform_selection",
            options=options,
            criteria=criteria,
            context=context,
        )

        # Map Decision Engine results to PlatformRecommendation objects
        recommendations = []
        for ev in result.ranked_options:
            option_data = ev.option_data
            recommendations.append(PlatformRecommendation(
                platform=ev.option_name,
                priority=ev.rank,
                rationale=ev.summary,
                suggested_objective=option_data.get("objective", "awareness"),
                budget_allocation=option_data.get("budget_share", "25-30%"),
                setup_effort=option_data.get("effort", "medium"),
            ))

        return recommendations

    def _build_criteria(self) -> List[CriterionDef]:
        """Define scoring criteria for platform evaluation."""
        return [
            CriterionDef(
                name="industry_fit",
                description="How well the platform fits the business industry",
                weight=0.25,
                scorer=self._score_industry_fit,
                knowledge_source="knowledge/marketing/benchmarks.md",
            ),
            CriterionDef(
                name="goal_alignment",
                description="How well the platform supports the growth goal",
                weight=0.20,
                scorer=self._score_goal_alignment,
                knowledge_source="core/marketing_knowledge.py",
            ),
            CriterionDef(
                name="budget_fit",
                description="Whether the business can afford this platform",
                weight=0.15,
                scorer=self._score_budget_fit,
                knowledge_source="core/marketing_knowledge.py",
            ),
            CriterionDef(
                name="maturity_fit",
                description="Whether the business can handle this platform's complexity",
                weight=0.15,
                scorer=self._score_maturity_fit,
                knowledge_source="core/marketing_knowledge.py",
            ),
            CriterionDef(
                name="audience_fit",
                description="How well the platform reaches the target audience",
                weight=0.15,
                scorer=self._score_audience_fit,
                knowledge_source=None,
            ),
            CriterionDef(
                name="benchmark_confidence",
                description="Confidence based on available benchmark data",
                weight=0.10,
                scorer=self._score_benchmark_confidence,
                knowledge_source="knowledge/marketing/benchmarks.md",
            ),
        ]

    # ── Scorer Functions ────────────────────────────────────────────────

    @staticmethod
    def _score_industry_fit(option: Dict, context: Dict) -> tuple:
        """Score how well this platform fits the business industry."""
        rank_index = option.get("_rank_index", 0)
        industry = context.get("industry", "")
        score = max(0.3, 1.0 - (rank_index * 0.15))
        rationale = (
            f"Top-ranked platform for {industry.replace('_', ' ')}"
            if rank_index == 0
            else f"Secondary platform for {industry.replace('_', ' ')}"
        )
        confidence = 0.8 if rank_index < 3 else 0.6
        return score, rationale, confidence

    @staticmethod
    def _score_goal_alignment(option: Dict, context: Dict) -> tuple:
        """Score how well the platform supports the growth goal."""
        platform = option.get("name", "")
        goal = context.get("dna", {}).growth_goal.lower() if hasattr(context.get("dna"), "growth_goal") else ""

        # Goal-platform fit matrix
        goal_map = {
            "lead generation": {"google": 0.9, "facebook": 0.8, "instagram": 0.6, "nextdoor": 0.7},
            "sales": {"google": 0.8, "instagram": 0.7, "meta": 0.8, "pinterest": 0.7},
            "brand awareness": {"instagram": 0.9, "tiktok": 0.8, "pinterest": 0.6, "facebook": 0.7},
            "website traffic": {"pinterest": 0.8, "google": 0.7, "tiktok": 0.6},
            "engagement": {"instagram": 0.9, "tiktok": 0.8, "facebook": 0.6},
        }

        score = 0.5
        rationale = "Platform has moderate alignment with business goal"
        confidence = 0.6

        for goal_key, platform_scores in goal_map.items():
            if goal_key in goal and platform in platform_scores:
                score = platform_scores[platform]
                rationale = f"Strong alignment with {goal_key} objective"
                confidence = 0.8
                break

        return score, rationale, confidence

    @staticmethod
    def _score_budget_fit(option: Dict, context: Dict) -> tuple:
        """Score whether the business can afford this platform."""
        platform = option.get("name", "")
        knowledge = context.get("knowledge")
        profile = context.get("profile")

        if not knowledge or not profile:
            return 0.5, "Budget fit unknown — using default", 0.3

        budget_tier = getattr(profile, "budget_tier", None)
        if not budget_tier:
            return 0.5, "No budget tier specified — assuming starter", 0.4

        budget_info = knowledge.get_minimum_budget(platform)
        min_monthly = budget_info.get("monthly", 500)
        tier_info = knowledge.get_budget_tier(budget_tier)
        max_monthly = tier_info.get("monthly_max", 2000)

        if max_monthly >= min_monthly:
            ratio = min(1.0, max_monthly / max(min_monthly, 1))
            return ratio, f"Budget ({budget_tier}) supports this platform", 0.8
        else:
            return 0.3, f"Platform may exceed {budget_tier} budget", 0.6

    @staticmethod
    def _score_maturity_fit(option: Dict, context: Dict) -> tuple:
        """Score whether the business can handle this platform's complexity."""
        effort = option.get("effort", "medium")
        maturity = context.get("maturity")

        if not maturity:
            return 0.5, "Maturity unknown — assuming moderate fit", 0.3

        level = maturity.level if hasattr(maturity, "level") else "beginner"

        # Beginner → low effort only
        if level == "beginner":
            if effort == "high":
                return 0.2, "Too complex for beginner — start with simpler platforms", 0.9
            elif effort == "medium":
                return 0.5, "Moderate complexity — may require guidance", 0.7
            return 0.9, "Beginner-friendly — easy to set up and manage", 0.9

        # Growing → low or medium effort
        if level == "growing":
            if effort == "high":
                return 0.4, "Advanced platform — allocate training time", 0.7
            return 0.8, "Appropriate for growing marketing capability", 0.8

        # Scaling → all effort levels acceptable
        if level == "scaling":
            return 0.9, "Team has capability to manage this platform", 0.9

        # Established → all platforms manageable
        return 1.0, "Established team can handle any platform", 1.0

    @staticmethod
    def _score_audience_fit(option: Dict, context: Dict) -> tuple:
        """Score how well the platform reaches the target audience."""
        platform = option.get("name", "")
        profile = context.get("profile")

        if not profile:
            return 0.6, "Audience unknown — assuming moderate fit", 0.3

        audience = (getattr(profile, "target_audience_summary", None) or "").lower()

        # Platform-audience affinity heuristics
        affinities = {
            "tiktok": (["young", "18-", "gen z", "teens"], 0.9),
            "facebook": (["35", "40", "parent", "family", "local"], 0.8),
            "instagram": (["visual", "fashion", "25-", "creative", "beauty"], 0.8),
            "pinterest": (["female", "wedding", "diy", "home", "decor"], 0.8),
            "nextdoor": (["local", "neighbor", "near", "community"], 0.9),
        }

        if platform in affinities:
            keywords, high_score = affinities[platform]
            if any(kw in audience for kw in keywords):
                return high_score, "Strong audience match for this platform", 0.8

        return 0.6, "Reasonable audience fit", 0.6

    @staticmethod
    def _score_benchmark_confidence(option: Dict, context: Dict) -> tuple:
        """Score confidence based on available benchmark data."""
        platform = option.get("name", "")
        knowledge = context.get("knowledge")
        industry = context.get("industry", "")

        if not knowledge:
            return 0.4, "No benchmark data available", 0.3

        benchmarks = knowledge.get_benchmarks(platform, industry)
        if benchmarks and (benchmarks.cpa_range or benchmarks.roas_benchmark):
            return 0.8, "Industry benchmarks available for performance projections", 0.8

        return 0.4, "Limited benchmark data — projections are estimates", 0.3
