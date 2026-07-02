"""
Campaign Intelligence types — output schemas for the Campaign Intelligence Engine.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class CampaignRecommendation(BaseModel):
    """A single campaign intelligence recommendation with full explainability."""
    campaign_id: str = Field(..., description="Campaign ID")
    campaign_name: str = Field(..., description="Campaign name")
    category: str = Field(..., description="budget, creative, bidding, tracking, audience")
    title: str = Field(..., description="Short recommendation title")
    description: str = Field(..., description="Detailed explanation")
    priority: str = Field(..., description="critical, high, medium, low")
    confidence: float = Field(..., ge=0.0, le=1.0)
    estimated_impact: str = Field(..., description="high, medium, low")
    estimated_effort: str = Field(..., description="15 minutes, 1 hour, etc.")
    reasoning: str = Field(..., description="Why this recommendation was generated (Decision Engine summary)")
    evidence: Dict[str, Any] = Field(default_factory=dict, description="Metric values that triggered this recommendation")
    knowledge_source: Optional[str] = Field(None, description="Knowledge source (benchmark file, rule file) that informed this decision")
    generated_at: str = Field(..., description="ISO-8601 timestamp")


class CampaignHealthAnalysis(BaseModel):
    """Complete health analysis for all campaigns of a business."""
    business_id: str
    campaign_count: int
    recommendations: List[CampaignRecommendation] = Field(default_factory=list)
    analyzed_at: str = Field(..., description="ISO-8601 timestamp")
