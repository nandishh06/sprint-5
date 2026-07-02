"""
Stage 8 (Refactored): Component-level Confidence System

Calculates confidence at multiple component levels and derives overall confidence.
Each component has its own scoring logic.
"""

from dataclasses import dataclass, field
from typing import Dict, List

from ...schemas.onboarding import ValidationWarning


@dataclass
class ComponentConfidence:
    """Confidence for a single component."""
    component: str
    score: float
    factors: List[str] = field(default_factory=list)


@dataclass
class ConfidenceReport:
    """Complete confidence report with per-component scores."""
    industry_confidence: ComponentConfidence
    persona_confidence: ComponentConfidence
    dna_confidence: ComponentConfidence
    maturity_confidence: ComponentConfidence
    overall: float

    def to_dict(self) -> Dict:
        return {
            "industry_confidence": {
                "score": self.industry_confidence.score,
                "factors": self.industry_confidence.factors,
            },
            "persona_confidence": {
                "score": self.persona_confidence.score,
                "factors": self.persona_confidence.factors,
            },
            "dna_confidence": {
                "score": self.dna_confidence.score,
                "factors": self.dna_confidence.factors,
            },
            "maturity_confidence": {
                "score": self.maturity_confidence.score,
                "factors": self.maturity_confidence.factors,
            },
            "overall": self.overall,
        }


class ConfidenceCalculator:
    """Calculates component-level and overall confidence."""

    def calculate(
        self,
        data: dict,
        warnings: List[ValidationWarning],
        has_sub_industry: bool,
    ) -> ConfidenceReport:
        """
        Calculate confidence for each component.

        Args:
            data: Normalized onboarding data
            warnings: Validation warnings from Stage 1
            has_sub_industry: Whether a sub-industry was detected

        Returns:
            ConfidenceReport with per-component scores
        """
        industry_conf = self._industry_confidence(data, has_sub_industry)
        persona_conf = self._persona_confidence(data)
        dna_conf = self._dna_confidence(data)
        maturity_conf = self._maturity_confidence(data)

        # Overall = weighted average
        overall = (
            industry_conf.score * 0.15
            + persona_conf.score * 0.20
            + dna_conf.score * 0.40
            + maturity_conf.score * 0.25
        ) / 1.0

        # Apply penalty for validation errors/warnings
        error_count = sum(1 for w in warnings if w.severity == "error")
        warning_count = sum(1 for w in warnings if w.severity == "warning")
        overall -= error_count * 0.1
        overall -= warning_count * 0.05
        overall = max(overall, 0.1)

        return ConfidenceReport(
            industry_confidence=industry_conf,
            persona_confidence=persona_conf,
            dna_confidence=dna_conf,
            maturity_confidence=maturity_conf,
            overall=round(overall, 4),
        )

    def _industry_confidence(self, data: dict, has_sub_industry: bool) -> ComponentConfidence:
        """Confidence in industry detection."""
        factors = ["Industry provided by user"]
        score = 0.7  # Base: user selected industry

        if has_sub_industry:
            score += 0.2
            factors.append("Sub-industry detected from keywords")

        if data["products_services"]:
            score += 0.05
            factors.append("Products/services support industry classification")

        if data["business_description"]:
            score += 0.05
            factors.append("Description supports industry classification")

        return ComponentConfidence(
            component="industry",
            score=min(score, 1.0),
            factors=factors,
        )

    def _persona_confidence(self, data: dict) -> ComponentConfidence:
        """Confidence in persona generation."""
        factors = ["Industry defaults applied"]
        score = 0.3  # Base: industry defaults

        if data["target_audience"]:
            score += 0.25
            factors.append("Target audience explicitly defined")

        if data["location"]:
            score += 0.1
            factors.append("Location provided")

        if data["pain_points"]:
            score += 0.15
            factors.append("Pain points provided")

        if data["preferred_tone"]:
            score += 0.1
            factors.append("Communication preference provided")

        if data["operating_region"]:
            score += 0.1
            factors.append("Operating region provided")

        return ComponentConfidence(
            component="persona",
            score=min(score, 1.0),
            factors=factors,
        )

    def _dna_confidence(self, data: dict) -> ComponentConfidence:
        """Confidence in Business DNA generation."""
        factors = ["Base confidence"]
        score = 0.3

        if data["products_services"]:
            score += 0.15
            factors.append("Products/services defined")

        if data["business_description"]:
            score += 0.10
            factors.append("Business description provided")

        if data["target_audience"]:
            score += 0.10
            factors.append("Target audience defined")

        if data["business_goal"]:
            score += 0.10
            factors.append("Business goal defined")

        if data["website"]:
            score += 0.05
            factors.append("Website available")

        if data["instagram"] or data["facebook"]:
            score += 0.05
            factors.append("Social media presence detected")

        if data["pain_points"]:
            score += 0.05
            factors.append("Pain points identified")

        if data["competitors"]:
            score += 0.05
            factors.append("Competitors identified")

        if data["budget"]:
            score += 0.05
            factors.append("Budget provided")

        return ComponentConfidence(
            component="dna",
            score=min(score, 1.0),
            factors=factors,
        )

    def _maturity_confidence(self, data: dict) -> ComponentConfidence:
        """Confidence in maturity assessment."""
        factors: List[str] = []
        score = 0.2  # Base

        has_data_points = 0

        if data["budget"]:
            score += 0.15
            has_data_points += 1
            factors.append("Budget provided")

        if data["website"]:
            score += 0.15
            has_data_points += 1
            factors.append("Website present")

        if data["instagram"]:
            score += 0.10
            has_data_points += 1
            factors.append("Instagram active")

        if data["facebook"]:
            score += 0.10
            has_data_points += 1
            factors.append("Facebook active")

        if data["current_marketing_channels"]:
            score += 0.15
            has_data_points += 1
            factors.append("Marketing channels specified")

        if data["business_goal"]:
            score += 0.05
            has_data_points += 1
            factors.append("Business goal set")

        if data["competitors"]:
            score += 0.05
            has_data_points += 1
            factors.append("Competitive awareness")

        if data["target_audience"]:
            score += 0.05
            has_data_points += 1
            factors.append("Target audience defined")

        if not factors:
            factors.append("Limited data — low confidence")

        return ComponentConfidence(
            component="maturity",
            score=min(score, 1.0),
            factors=factors,
        )