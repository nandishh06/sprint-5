"""
Response schemas for the complete customer-facing API.

Combines Business Intelligence output and Growth Blueprint output
into a single response so the frontend needs only one request.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from .onboarding import (
    BusinessDnaOutput,
    BusinessMaturityOutput,
    BusinessProfileOutput,
    CustomerPersona,
    ValidationWarning,
)
from .blueprint import (
    BlueprintPhase,
    BudgetAllocation,
    GrowthBlueprintOutput,
    PlatformRecommendation,
    Risk,
)


class BlueprintSummary(BaseModel):
    """Growth Blueprint data included in the onboarding response."""
    blueprint_name: str = Field(..., description="Blueprint name")
    summary: str = Field(..., description="Executive summary")
    strategy: Dict[str, Any] = Field(default_factory=dict, description="Growth strategy")
    platform_recommendations: List[PlatformRecommendation] = Field(
        default_factory=list, description="Ranked platform recommendations"
    )
    budget_allocation: Optional[BudgetAllocation] = Field(
        None, description="Budget allocation"
    )
    phases: List[BlueprintPhase] = Field(
        default_factory=list, description="Phased action plan"
    )
    risks: List[Risk] = Field(default_factory=list, description="Identified risks")
    expected_outcomes: Dict[str, str] = Field(
        default_factory=dict, description="Projected outcomes"
    )
    generated_at: str = Field(..., description="ISO-8601 timestamp")

    @classmethod
    def from_blueprint_output(cls, output: GrowthBlueprintOutput) -> "BlueprintSummary":
        """Build from a GrowthBlueprintOutput."""
        return cls(
            blueprint_name=output.blueprint_name,
            summary=output.summary,
            strategy=output.strategy,
            platform_recommendations=output.platform_recommendations,
            budget_allocation=output.budget_allocation,
            phases=output.phases,
            risks=output.risks,
            expected_outcomes=output.expected_outcomes,
            generated_at=output.generated_at,
        )


class FullOnboardingResponse(BaseModel):
    """
    Complete onboarding response returned by POST /api/v1/onboarding.

    Contains everything a business owner needs to see after submitting
    their business information: Business DNA, maturity, customer persona,
    profile, and the full Growth Blueprint.
    """
    # ── Business Intelligence ──────────────────────────────────
    business_id: str = Field(..., description="Unique business identifier")
    business_dna: BusinessDnaOutput = Field(..., description="Structured Business DNA")
    business_maturity: BusinessMaturityOutput = Field(
        ..., description="Maturity assessment"
    )
    customer_persona: CustomerPersona = Field(
        ..., description="Generated customer persona"
    )
    business_profile: BusinessProfileOutput = Field(
        ..., description="Normalized business profile"
    )
    validation_warnings: List[ValidationWarning] = Field(
        default_factory=list, description="Data quality warnings"
    )
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Overall confidence")
    processed_at: str = Field(..., description="When BI was processed")

    # ── Growth Blueprint ───────────────────────────────────────
    growth_blueprint: BlueprintSummary = Field(
        ..., description="The generated Growth Blueprint"
    )
