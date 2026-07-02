"""
Risk Analyzer — Detects business and marketing risks from BI data gaps.

Identifies risks based on missing or incomplete business data,
industry-specific vulnerabilities, and marketing maturity gaps.
"""

from typing import List, Optional

from ...schemas.onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
)
from ...schemas.blueprint import Risk
from ...core.marketing_knowledge import MarketingKnowledge


class RiskAnalyzer:
    """
    Analyzes business data for risks that could impact campaign success.

    Each risk includes likelihood, impact, and mitigation strategy.
    """

    def __init__(self, knowledge: Optional[MarketingKnowledge] = None):
        self.knowledge = knowledge or MarketingKnowledge()

    def analyze(
        self,
        profile: BusinessProfileOutput,
        dna: BusinessDnaOutput,
        maturity: BusinessMaturityOutput,
    ) -> List[Risk]:
        """Identify risks based on business data gaps and context."""
        risks: List[Risk] = []

        # Infrastructure risks
        risks.extend(self._check_infrastructure_risks(profile))

        # Marketing experience risks
        risks.extend(self._check_maturity_risks(maturity, profile))

        # Strategic risks
        risks.extend(self._check_strategic_risks(dna, profile))

        # Industry-specific risks
        risks.extend(self._check_industry_risks(profile.industry))

        return risks

    def _check_infrastructure_risks(
        self, profile: BusinessProfileOutput,
    ) -> List[Risk]:
        """Check for missing infrastructure that limits campaign effectiveness."""
        risks: List[Risk] = []

        if not profile.website:
            risks.append(Risk(
                risk="No website limits campaign effectiveness",
                likelihood="high",
                impact="high",
                mitigation="Build landing page before launching paid campaigns. Use lead forms as interim solution.",
            ))

        if not profile.social_media:
            risks.append(Risk(
                risk="No social media presence reduces trust signals",
                likelihood="high",
                impact="medium",
                mitigation="Set up business profiles on primary platforms before advertising.",
            ))

        return risks

    def _check_maturity_risks(
        self, maturity: BusinessMaturityOutput, profile: BusinessProfileOutput,
    ) -> List[Risk]:
        """Check for risks related to marketing experience and resources."""
        risks: List[Risk] = []

        if maturity.level in ("beginner", "growing"):
            risks.append(Risk(
                risk="Limited marketing experience may lead to budget waste",
                likelihood="medium",
                impact="high",
                mitigation="Start with conservative budgets. Focus on one platform until ROAS is proven.",
            ))

        if len(profile.marketing_channels) <= 1:
            risks.append(Risk(
                risk="No existing marketing channels limits learning data",
                likelihood="medium",
                impact="medium",
                mitigation="Use industry benchmarks for initial targeting. Plan for 2-week learning phase.",
            ))

        return risks

    def _check_strategic_risks(
        self, dna: BusinessDnaOutput, profile: BusinessProfileOutput,
    ) -> List[Risk]:
        """Check for strategic risks from missing business definition."""
        risks: List[Risk] = []

        if not dna.business_strengths:
            risks.append(Risk(
                risk="Undifferentiated positioning may increase CAC",
                likelihood="medium",
                impact="medium",
                mitigation="Develop clear unique value proposition before scaling campaigns.",
            ))

        if not dna.growth_goal or dna.growth_goal == "Brand awareness and customer acquisition":
            risks.append(Risk(
                risk="Generic growth goal may lead to unfocused campaign strategy",
                likelihood="low",
                impact="medium",
                mitigation="Define specific, measurable growth objectives before launching campaigns.",
            ))

        return risks

    def _check_industry_risks(self, industry: str) -> List[Risk]:
        """Check for industry-specific risks from MarketingKnowledge."""
        raw_risks = self.knowledge.get_industry_risks(industry)
        return [
            Risk(
                risk=r["risk"],
                likelihood=r.get("likelihood", "medium"),
                impact=r.get("impact", "medium"),
                mitigation=r.get("mitigation", ""),
            )
            for r in raw_risks
        ]
