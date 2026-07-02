"""
Blueprint Validator — Validates Business Intelligence input before blueprint generation.

Follows the engine contract:
  Input → Validate → Read Knowledge → Apply Decision Logic → Generate Output → Return Result
"""

from typing import List

from ...schemas.onboarding import OnboardingResponse, ValidationWarning
from ...schemas.blueprint import GrowthBlueprintOutput


class BlueprintValidator:
    """Validates BI input consistency for blueprint generation."""

    def validate(self, bi_result: OnboardingResponse) -> List[ValidationWarning]:
        """
        Validate that the BI result has sufficient data for blueprint generation.

        Returns warnings, not errors — blueprints can be generated with
        partial data but will have lower confidence.
        """
        warnings: List[ValidationWarning] = []

        profile = bi_result.business_profile
        dna = bi_result.business_dna

        if not profile.business_name:
            warnings.append(ValidationWarning(
                field="business_name",
                message="Business name is missing — blueprint naming will use defaults",
                severity="warning",
            ))

        if not profile.industry:
            warnings.append(ValidationWarning(
                field="industry",
                message="Industry is missing — platform recommendations will use generic defaults",
                severity="warning",
            ))

        if not dna.growth_goal or dna.growth_goal == "Brand awareness and customer acquisition":
            warnings.append(ValidationWarning(
                field="growth_goal",
                message="Growth goal is generic — platform and budget recommendations may be less targeted",
                severity="info",
            ))

        if not profile.budget_tier:
            warnings.append(ValidationWarning(
                field="budget_tier",
                message="Budget tier is unknown — using starter budget as default",
                severity="info",
            ))

        if bi_result.confidence_score < 0.3:
            warnings.append(ValidationWarning(
                field="confidence_score",
                message=f"Low BI confidence ({bi_result.confidence_score:.2f}) — blueprint recommendations will have reduced reliability",
                severity="warning",
            ))

        return warnings

    def validate_blueprint(self, blueprint: GrowthBlueprintOutput) -> List[ValidationWarning]:
        """Validate the generated blueprint for internal consistency."""
        warnings: List[ValidationWarning] = []

        if not blueprint.phases:
            warnings.append(ValidationWarning(
                field="phases",
                message="No phases generated — blueprint is empty",
                severity="error",
            ))

        if not blueprint.platform_recommendations:
            warnings.append(ValidationWarning(
                field="platform_recommendations",
                message="No platforms recommended — execution guidance will be limited",
                severity="warning",
            ))

        return warnings
