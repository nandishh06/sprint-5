"""
Budget Allocator — Determines optimal budget allocation using the Decision Engine.

Evaluates allocation options across multiple factors:
  - Business goal alignment
  - Industry fit
  - Platform priority
  - Expected CPA/ROAS
  - Business maturity
  - Growth strategy

Each allocation decision includes structured reasoning explaining WHY
the budget was distributed this way.
"""

from typing import Any, Dict, List, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
)
from ...schemas.blueprint import BudgetAllocation, PlatformRecommendation
from ...core.marketing_knowledge import MarketingKnowledge
from ...core.decision_engine import DecisionEngine, CriterionDef


class BudgetAllocator:
    """
    Allocates budget across platforms using the Decision Engine.

    Defines allocation criteria and delegates evaluation to the
    Decision Engine for scoring, ranking, and explanation generation.
    """

    def __init__(
        self,
        knowledge: Optional[MarketingKnowledge] = None,
        decision_engine: Optional[DecisionEngine] = None,
    ):
        self.knowledge = knowledge or MarketingKnowledge()
        self.de = decision_engine or DecisionEngine()

    def allocate(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        platforms: List[PlatformRecommendation],
    ) -> BudgetAllocation:
        """Determine optimal budget allocation using the Decision Engine."""
        tier = profile.budget_tier or "starter"
        tier_info = self.knowledge.get_budget_tier(tier)

        # Build allocation options — one per platform
        options = self._build_allocation_options(platforms, profile, dna, maturity, tier, tier_info)

        # Build context for scorer functions
        context = {
            "profile": profile,
            "dna": dna,
            "maturity": maturity,
            "tier": tier,
            "tier_info": tier_info,
            "knowledge": self.knowledge,
        }

        # Define allocation scoring criteria
        criteria = self._build_criteria()

        # Evaluate using Decision Engine
        result = self.de.evaluate(
            decision_type="budget_allocation",
            options=options,
            criteria=criteria,
            context=context,
        )

        # Build platform split from ranked results
        platform_split: Dict[str, str] = {}
        for ev in result.ranked_options:
            platform_name = ev.option_name
            share = ev.option_data.get("share", "0%")
            platform_split[platform_name] = share

        # Build strategic recommendation from decision log
        recommendation = self._build_summary_recommendation(
            result, options, tier, tier_info, profile, dna, maturity
        )

        return BudgetAllocation(
            total_monthly_estimate=tier_info.get("monthly_range", "$500 - $2,000"),
            platform_split=platform_split,
            recommendation=recommendation,
        )

    def _build_allocation_options(
        self,
        platforms: List[PlatformRecommendation],
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
        tier: str,
        tier_info: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Build option dicts for each platform."""
        total = min(len(platforms), 3)
        base_shares = ["50-60%", "25-30%", "10-15%"] if total == 3 else ["60-70%", "30-40%"]

        options = []
        for i, platform in enumerate(platforms[:3]):
            if i >= len(base_shares):
                break

            share = base_shares[i]
            expected_cpa = self._estimate_cpa(platform.platform, profile.industry)
            expected_roas = self._estimate_roas(platform.platform, profile.industry)

            options.append({
                "name": platform.platform,
                "share": share,
                "rank": i + 1,
                "priority": platform.priority,
                "expected_cpa": expected_cpa,
                "expected_roas": expected_roas,
                "objective": platform.suggested_objective,
            })

        return options

    def _build_criteria(self) -> List[CriterionDef]:
        """Define scoring criteria for budget allocation."""
        return [
            CriterionDef(
                name="platform_priority",
                description="Higher-priority platforms should get larger budget shares",
                weight=0.30,
                scorer=self._score_platform_priority,
                knowledge_source=None,
            ),
            CriterionDef(
                name="goal_alignment",
                description="Budget should align with the primary growth goal",
                weight=0.25,
                scorer=self._score_goal_alignment,
                knowledge_source=None,
            ),
            CriterionDef(
                name="maturity_appropriateness",
                description="Budget allocation should match business maturity",
                weight=0.20,
                scorer=self._score_maturity_appropriateness,
                knowledge_source=None,
            ),
            CriterionDef(
                name="benchmark_support",
                description="Confidence based on available CPA/ROAS benchmarks",
                weight=0.15,
                scorer=self._score_benchmark_support,
                knowledge_source="knowledge/marketing/benchmarks.md",
            ),
            CriterionDef(
                name="diversification_value",
                description="Value of diversifying across multiple platforms",
                weight=0.10,
                scorer=self._score_diversification,
                knowledge_source=None,
            ),
        ]

    # ── Scorer Functions ────────────────────────────────────────────────

    @staticmethod
    def _score_platform_priority(option: Dict, context: Dict) -> tuple:
        """Score based on platform priority rank."""
        rank = option.get("rank", 99)
        share = option.get("share", "0%")

        if rank == 1:
            return 1.0, f"Primary platform — receives lead share ({share})", 1.0
        elif rank == 2:
            return 0.7, f"Secondary platform — receives {share} for expansion", 0.9
        else:
            return 0.4, f"Experimental platform — receives {share} for testing", 0.8

    @staticmethod
    def _score_goal_alignment(option: Dict, context: Dict) -> tuple:
        """Score how well the platform's objective aligns with the business goal."""
        objective = option.get("objective", "awareness")
        dna = context.get("dna")
        goal = dna.growth_goal.lower() if hasattr(dna, "growth_goal") else ""

        # Objective-goal alignment matrix
        alignment = {
            "leads": ["lead", "appointment", "customer", "client"],
            "sales": ["sale", "revenue", "sell", "order"],
            "awareness": ["aware", "reach", "visibility", "brand"],
            "traffic": ["traffic", "visit", "website"],
            "engagement": ["engage", "social", "community", "follow"],
        }

        for obj_key, goal_keywords in alignment.items():
            if objective == obj_key and any(kw in goal for kw in goal_keywords):
                return 0.9, f"Platform objective ({objective}) aligns with {obj_key} goal", 0.8

        return 0.5, "Moderate alignment with business goal", 0.6

    @staticmethod
    def _score_maturity_appropriateness(option: Dict, context: Dict) -> tuple:
        """Score how appropriate the allocation is for the business maturity."""
        rank = option.get("rank", 99)
        share = option.get("share", "0%")
        maturity = context.get("maturity")

        if not maturity:
            return 0.5, "Maturity unknown", 0.3

        level = maturity.level if hasattr(maturity, "level") else "beginner"

        # Beginner: primary gets most, secondary gets conservative share
        if level == "beginner":
            if rank == 1:
                return 0.9, f"Conservative focus on primary — {share} builds learning data", 0.9
            elif rank == 2:
                return 0.6, f"Limited secondary spend ({share}) — focus on one platform first", 0.8
            return 0.3, "Minimal experimental spend — proves concept before expanding", 0.8

        # Growing: balanced primary/secondary
        if level == "growing":
            if rank <= 2:
                return 0.8, f"Growth-stage distribution — {share} supports proven channels", 0.8
            return 0.5, "Small experiment allocation", 0.7

        # Scaling/Established: full diversification
        return 0.8, "Full-funnel allocation appropriate for maturity level", 0.9

    @staticmethod
    def _score_benchmark_support(option: Dict, context: Dict) -> tuple:
        """Score based on available benchmark data for performance projections."""
        knowledge = context.get("knowledge")
        profile = context.get("profile")
        expected_cpa = option.get("expected_cpa")
        expected_roas = option.get("expected_roas")

        confidence = 0.5
        rationale = "Limited benchmark data"

        if expected_cpa:
            confidence += 0.2
            rationale = f"CPA benchmarks available: {expected_cpa}"

        if expected_roas:
            confidence += 0.2
            rationale = f"ROAS benchmarks available: {expected_roas}"

        if expected_cpa and expected_roas:
            confidence += 0.1
            rationale = f"Full benchmark support — CPA: {expected_cpa}, ROAS: {expected_roas}"

        if not knowledge or not profile:
            return 0.4, "No benchmark data from knowledge layer", 0.3

        return min(confidence, 1.0), rationale, min(confidence, 1.0)

    @staticmethod
    def _score_diversification(option: Dict, context: Dict) -> tuple:
        """Score the diversification value of this allocation."""
        rank = option.get("rank", 99)
        total_platforms = context.get("total_platforms", 3)

        if total_platforms <= 1:
            return 0.3, "Single platform — no diversification benefit", 0.9

        if rank == 1:
            return 0.6, "Primary platform — core of the portfolio", 0.9
        elif rank == 2:
            return 0.8, f"Secondary platform — valuable diversification ({rank}/{total_platforms})", 0.8
        else:
            return 0.9, "Experimental platform — highest diversification value", 0.7

    # ── Helpers ─────────────────────────────────────────────────────────

    def _estimate_cpa(self, platform: str, industry: str) -> Optional[str]:
        benchmarks = self.knowledge.get_benchmarks(platform, industry)
        if benchmarks and benchmarks.cpa_range:
            return f"${benchmarks.cpa_range[0]}-${benchmarks.cpa_range[1]}"
        return None

    def _estimate_roas(self, platform: str, industry: str) -> Optional[str]:
        benchmarks = self.knowledge.get_benchmarks(platform, industry)
        if benchmarks and benchmarks.roas_benchmark:
            return f"{benchmarks.roas_benchmark}:1"
        return None

    def _build_summary_recommendation(
        self,
        result: Any,
        options: List[Dict[str, Any]],
        tier: str,
        tier_info: Dict[str, Any],
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
    ) -> str:
        """Build the final budget strategy explanation."""
        parts: List[str] = []

        # Tier + strategy
        parts.append(f"Budget tier: {tier.upper()} ({tier_info.get('monthly_range', 'N/A')})")
        parts.append(f"Strategy: {tier_info.get('recommended_strategy', 'Start with one platform')}")

        # Goal + maturity
        parts.append(f"Primary goal: {dna.growth_goal}")
        parts.append(f"Business maturity: {maturity.label}")

        # Per-platform details with scores
        for ev in result.ranked_options:
            parts.append(
                f"{ev.option_name} (score: {ev.composite_score:.2f}, confidence: {ev.overall_confidence:.2f}): "
                f"{ev.option_data.get('share', '0%')}"
            )

        # Maturity guidance
        guidance = {
            "beginner": "Focus on learning and baseline establishment. Scale only after ROAS > 2.0.",
            "growing": "Test 2-3 platforms. Increase budget on winners, cut losers.",
            "scaling": "Diversify across channels. Implement full-funnel tracking.",
            "established": "Optimize for efficiency. Allocate 10-15% for experimental channels.",
        }
        parts.append(guidance.get(maturity.level if hasattr(maturity, 'level') else "beginner",
                                  "Build and optimize growth channels"))

        return " | ".join(parts)
