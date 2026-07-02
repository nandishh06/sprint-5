"""
Growth Blueprint Engine — Coordinator only.

Orchestrates specialized modules to produce a Growth Blueprint.
Does NOT contain business logic or hardcoded marketing knowledge.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ...schemas.onboarding import OnboardingResponse
from ...schemas.blueprint import GrowthBlueprintOutput
from ...core.marketing_knowledge import MarketingKnowledge

from .validator import BlueprintValidator
from .platform_selector import PlatformSelector
from .budget_allocator import BudgetAllocator
from .action_generator import ActionGenerator
from .milestone_builder import MilestoneBuilder
from .risk_analyzer import RiskAnalyzer
from .projection_engine import ProjectionEngine


class GrowthBlueprintEngine:
    """
    Generates Growth Blueprints by orchestrating specialized modules.

    Input:  OnboardingResponse (Business Intelligence output)
    Output: GrowthBlueprintOutput (structured growth plan)

    Lifecycle:
        Validate → Read Knowledge → Select Platforms → Allocate Budget →
        Generate Phases → Build Milestones → Analyze Risks → Project Outcomes
    """

    def __init__(
        self,
        knowledge: Optional[MarketingKnowledge] = None,
        validator: Optional[BlueprintValidator] = None,
        platform_selector: Optional[PlatformSelector] = None,
        budget_allocator: Optional[BudgetAllocator] = None,
        action_generator: Optional[ActionGenerator] = None,
        milestone_builder: Optional[MilestoneBuilder] = None,
        risk_analyzer: Optional[RiskAnalyzer] = None,
        projection_engine: Optional[ProjectionEngine] = None,
    ):
        self.knowledge = knowledge or MarketingKnowledge()
        self.validator = validator or BlueprintValidator()
        self.platform_selector = platform_selector or PlatformSelector(self.knowledge)
        self.budget_allocator = budget_allocator or BudgetAllocator(self.knowledge)
        self.action_generator = action_generator or ActionGenerator(self.knowledge)
        self.milestone_builder = milestone_builder or MilestoneBuilder(self.knowledge)
        self.risk_analyzer = risk_analyzer or RiskAnalyzer(self.knowledge)
        self.projection_engine = projection_engine or ProjectionEngine(self.knowledge)

    def generate(self, bi_result: OnboardingResponse) -> GrowthBlueprintOutput:
        """Generate a complete Growth Blueprint from Business Intelligence data."""
        profile = bi_result.business_profile
        dna = bi_result.business_dna
        maturity = bi_result.business_maturity

        # 1. Validate input
        self.validator.validate(bi_result)  # warnings available for logging

        # 2. Read knowledge — done implicitly via module constructors

        # 3. Select platforms (multi-dimensional evaluation)
        platforms = self.platform_selector.select(bi_result)

        # 4. Allocate budget
        budget = self.budget_allocator.allocate(profile, dna, maturity, platforms)

        # 5. Generate phased actions
        phases = self.action_generator.generate_phases(profile, dna, maturity, platforms)

        # 6. Build milestones (embedded in phases by action_generator)
        # 7. Analyze risks
        risks = self.risk_analyzer.analyze(profile, dna, maturity)

        # 8. Project outcomes
        outcomes = self.projection_engine.project(dna, profile, maturity, budget)

        # 9. Compose blueprint
        strategy = self._build_strategy(dna, profile, maturity)
        summary = self._build_summary(profile, dna, maturity, platforms, outcomes)

        return GrowthBlueprintOutput(
            business_id="",
            blueprint_name=f"{profile.business_name} — Growth Blueprint",
            summary=summary,
            strategy=strategy,
            platform_recommendations=platforms,
            budget_allocation=budget,
            phases=phases,
            risks=risks,
            expected_outcomes=outcomes,
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def _build_strategy(
        self,
        dna: Any,
        profile: Any,
        maturity: Any,
    ) -> Dict[str, str]:
        """Build the overall growth strategy from knowledge."""
        return {
            "approach": self.knowledge.get_strategy_framework(profile.industry),
            "focus": self._maturity_focus(maturity.level),
            "primary_goal": dna.growth_goal,
            "target_market": dna.target_market,
            "differentiator": dna.brand_positioning,
            "maturity_context": maturity.label,
        }

    def _maturity_focus(self, level: str) -> str:
        foci = {
            "beginner": "Establish digital foundation and brand presence",
            "growing": "Build momentum through consistent channel execution",
            "scaling": "Scale proven channels and expand to new audiences",
            "established": "Optimize for efficiency and diversify revenue streams",
        }
        return foci.get(level, "Build and optimize growth channels")

    def _build_summary(
        self,
        profile: Any,
        dna: Any,
        maturity: Any,
        platforms: List[Any],
        outcomes: Dict[str, str],
    ) -> str:
        industry = profile.industry.replace("_", " ")
        platforms_str = ", ".join(p.platform for p in platforms[:3])
        month_3 = outcomes.get("month_3", "scalable growth engine")

        return (
            f"{profile.business_name} is a {industry} business at the {maturity.label.lower()} stage "
            f"with a primary goal of {dna.growth_goal.lower()}. "
            f"This blueprint recommends a {maturity.level}-focused approach starting with "
            f"{platforms_str}. "
            f"The plan spans 12 weeks across 4 phases: foundation setup, campaign launch, "
            f"scale & expansion, and optimize & diversify. "
            f"Expected outcome: {month_3}."
        )
