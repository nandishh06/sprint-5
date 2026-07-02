"""
Projection Engine — Projects expected outcomes based on business context.

Uses maturity templates, industry benchmarks, and strategic goals
to project reasonable outcomes across monthly intervals.
"""

from typing import Dict, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
)
from ...schemas.blueprint import BudgetAllocation
from ...core.marketing_knowledge import MarketingKnowledge


class ProjectionEngine:
    """
    Projects expected campaign outcomes based on business profile,
    maturity, and budget. Uses knowledge layer for benchmark-based
    projections rather than arbitrary targets.
    """

    def __init__(self, knowledge: Optional[MarketingKnowledge] = None):
        self.knowledge = knowledge or MarketingKnowledge()

    def project(
        self,
        dna: BusinessDnaOutput,
        profile: BusinessProfileOutput,
        maturity: BusinessMaturityOutput,
        budget: Optional[BudgetAllocation] = None,
    ) -> Dict[str, str]:
        """
        Project expected outcomes over monthly intervals.

        Returns a dict of month_label → outcome_description.
        Projections are conservative and benchmark-based.
        """
        outcomes: Dict[str, str] = {}

        # Load maturity-based monthly templates
        maturity_outcomes = self.knowledge.get_maturity_outcomes(maturity.level)
        for month, outcome in maturity_outcomes.items():
            outcomes[month] = outcome

        # Add industry-specific strategic goal
        outcomes["strategic_goal"] = self.knowledge.get_industry_goal(profile.industry)

        # Adjust projections based on confidence
        if dna.confidence_score < 0.4:
            outcomes["month_1"] = outcomes.get("month_1", "") + (
                " (note: low confidence due to limited business data — projections are estimates)"
            )

        # Add budget context if available
        if budget:
            outcomes["budget_context"] = (
                f"Based on {profile.budget_tier or 'starter'} tier budget "
                f"({budget.total_monthly_estimate})"
            )

        return outcomes
