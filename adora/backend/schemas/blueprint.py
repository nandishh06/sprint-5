"""
Pydantic schemas for the Growth Blueprint Engine.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class BlueprintAction(BaseModel):
    """A specific action item within a growth blueprint phase."""
    title: str = Field(..., description="Action title")
    description: str = Field(..., description="What to do and why")
    action_type: str = Field(..., description="setup, create, optimize, monitor, learn")
    priority: int = Field(..., ge=1, le=5, description="Priority (1=highest)")
    order: int = Field(..., ge=0, description="Execution order within phase")
    estimated_effort: str = Field(..., description="minutes, hours, days, weeks")
    depends_on: List[int] = Field(default_factory=list, description="Action order indices this depends on")


class BlueprintMilestone(BaseModel):
    """A milestone marking key achievements."""
    title: str = Field(..., description="Milestone title")
    description: str = Field(..., description="What this milestone represents")
    target_week: int = Field(..., ge=1, description="Target week from start")
    metric_target: str = Field(..., description="KPI to track")
    metric_value: str = Field(..., description="Target value")


class BlueprintPhase(BaseModel):
    """A phase of the growth blueprint."""
    name: str = Field(..., description="Phase name")
    week_start: int = Field(..., ge=1, description="Starting week")
    week_end: int = Field(..., ge=1, description="Ending week")
    objective: str = Field(..., description="Phase objective")
    actions: List[BlueprintAction] = Field(default_factory=list, description="Actions in this phase")
    milestones: List[BlueprintMilestone] = Field(default_factory=list, description="Milestones in this phase")


class PlatformRecommendation(BaseModel):
    """Recommendation for a specific advertising platform."""
    platform: str = Field(..., description="Platform name")
    priority: int = Field(..., ge=1, le=5, description="Priority (1=highest)")
    rationale: str = Field(..., description="Why this platform is recommended")
    suggested_objective: str = Field(..., description="Campaign objective for this platform")
    budget_allocation: Optional[str] = Field(None, description="Recommended budget % or amount")
    setup_effort: str = Field(..., description="Effort to set up")


class BudgetAllocation(BaseModel):
    """Recommended budget allocation."""
    total_monthly_estimate: str = Field(..., description="Estimated monthly budget range")
    platform_split: Dict[str, str] = Field(default_factory=dict, description="Platform allocation")
    recommendation: str = Field(..., description="Budget strategy recommendation")


class Risk(BaseModel):
    """Identified risk in the growth plan."""
    risk: str = Field(..., description="Risk description")
    likelihood: str = Field(..., description="low, medium, high")
    impact: str = Field(..., description="low, medium, high")
    mitigation: str = Field(..., description="How to mitigate")


class GrowthBlueprintOutput(BaseModel):
    """Complete output from the Growth Blueprint Engine."""
    business_id: str = Field(default="", description="Business ID (set by service)")
    blueprint_name: str = Field(..., description="Blueprint name")
    summary: str = Field(..., description="Executive summary")
    strategy: Dict[str, Any] = Field(default_factory=dict, description="Overall growth strategy")
    platform_recommendations: List[PlatformRecommendation] = Field(default_factory=list)
    budget_allocation: Optional[BudgetAllocation] = None
    phases: List[BlueprintPhase] = Field(default_factory=list)
    risks: List[Risk] = Field(default_factory=list)
    expected_outcomes: Dict[str, str] = Field(default_factory=dict)
    generated_at: str = Field(..., description="ISO-8601 timestamp")
