"""
Pydantic schemas for the onboarding flow.

These define the input/output contracts for the Business Intelligence Engine.
"""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class OnboardingRequest(BaseModel):
    """Input schema for the onboarding endpoint."""
    business_name: str = Field(..., min_length=1, max_length=255)
    industry: str = Field(..., min_length=1, max_length=50)
    business_type: Optional[str] = Field(None, max_length=100)
    products_services: Optional[str] = Field(None, max_length=2000)
    business_description: Optional[str] = Field(None, max_length=2000)
    website: Optional[str] = Field(None, max_length=500)
    instagram: Optional[str] = Field(None, max_length=500)
    facebook: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, max_length=255)
    operating_region: Optional[str] = Field(None, max_length=255)
    target_audience: Optional[str] = Field(None, max_length=1000)
    budget: Optional[str] = Field(None, max_length=100)
    business_goal: Optional[str] = Field(None, max_length=500)
    current_marketing_channels: Optional[str] = Field(None, max_length=500)
    pain_points: Optional[str] = Field(None, max_length=1000)
    preferred_tone: Optional[str] = Field(None, max_length=100)
    brand_style: Optional[str] = Field(None, max_length=500)
    primary_cta: Optional[str] = Field(None, max_length=200)
    competitors: Optional[str] = Field(None, max_length=1000)

    @field_validator("industry")
    @classmethod
    def validate_industry(cls, v: str) -> str:
        valid = {
            "fashion", "jewelry", "skincare", "beauty",
            "salon", "clinic", "gym", "local_service",
        }
        if v.lower() not in valid:
            raise ValueError(
                f"Unsupported industry '{v}'. Supported: {', '.join(sorted(valid))}"
            )
        return v.lower()


class ValidationWarning(BaseModel):
    """A warning about missing or suspicious data."""
    field: str
    message: str
    severity: str = "info"  # "info", "warning", "error"


class BusinessDnaOutput(BaseModel):
    """Structured Business DNA output from the engine."""
    business_identity: str = Field(..., description="Core business identity statement")
    brand_positioning: str = Field(..., description="How the brand positions itself")
    target_market: str = Field(..., description="Primary target market description")
    core_offer: str = Field(..., description="Core product/service offering")
    audience_type: str = Field(..., description="B2B, B2C, DTC, etc.")
    audience_intent: str = Field(..., description="Buying intent level")
    business_category: str = Field(..., description="Category within industry")
    marketing_maturity: str = Field(..., description="Marketing maturity level")
    communication_style: str = Field(..., description="Recommended communication style")
    brand_voice: str = Field(..., description="Brand voice description")
    growth_goal: str = Field(..., description="Primary growth goal")
    business_strengths: List[str] = Field(default_factory=list)
    potential_weaknesses: List[str] = Field(default_factory=list)
    estimated_complexity: str = Field(..., description="Campaign complexity estimate")
    confidence_score: float = Field(..., ge=0.0, le=1.0)


class BusinessMaturityOutput(BaseModel):
    """Business maturity classification."""
    level: str = Field(..., description="beginner, growing, scaling, established")
    label: str = Field(..., description="Human-readable label")
    score: int = Field(..., ge=0, le=100)
    indicators: List[str] = Field(default_factory=list)


class CustomerPersona(BaseModel):
    """Generated customer persona from onboarding data."""
    age_group: str = Field(..., description="Target age range")
    location: str = Field(..., description="Target location")
    pain_points: List[str] = Field(default_factory=list)
    buying_motivation: str = Field(..., description="Primary buying motivation")
    preferred_platforms: List[str] = Field(default_factory=list)
    buying_behaviour: str = Field(..., description="Buying behavior description")


class BusinessProfileOutput(BaseModel):
    """Normalized Business Profile output."""
    business_name: str
    industry: str
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    social_media: Dict[str, str] = Field(default_factory=dict)
    location: Optional[str] = None
    operating_region: Optional[str] = None
    target_audience_summary: Optional[str] = None
    budget_tier: Optional[str] = None
    primary_goal: Optional[str] = None
    marketing_channels: List[str] = Field(default_factory=list)
    pain_points: List[str] = Field(default_factory=list)
    preferred_tone: Optional[str] = None
    brand_style: Optional[str] = None
    primary_cta: Optional[str] = None
    competitors: List[str] = Field(default_factory=list)


class OnboardingResponse(BaseModel):
    """Complete response from the Business Intelligence Engine."""
    business_id: str
    business_dna: BusinessDnaOutput
    business_maturity: BusinessMaturityOutput
    customer_persona: CustomerPersona
    business_profile: BusinessProfileOutput
    validation_warnings: List[ValidationWarning] = Field(default_factory=list)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    processed_at: str = Field(..., description="ISO-8601 timestamp")