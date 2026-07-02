"""
Adora Domain Models — Phase 1
==============================
Complete SQLAlchemy 2.x domain models for the AI Growth Operating System.

These models are the verified, minimal set for Phase 1 MVP.
See docs/domain-model-verification.md for the full verification report
and docs/domain-model-explanations.md for model rationale.

Phase 2+ models (deferred):
- BudgetPlan, BudgetAllocation, BudgetRule
- Audit, AuditCheckResult
- ConversionEvent, TrackingCheck
- Creative, Playbook, KnowledgeReference, Rule
- Metric (table), Benchmark, CampaignMetric
- Workspace
- DecisionLog, OptimizationEvent, LearningEntry

Architecture:
- Base model provides UUID PKs and timestamps
- Models are organized by domain module
- JSON columns for flexible/extensible schemas
- Enum types for constrained values
"""

from .base import Base, TimestampMixin, UUIDMixin
from .organization import Organization, User, OrganizationMember, Subscription
from .business import (
    Business, BusinessProfile, BusinessDNA, BusinessGoal,
    BusinessLocation, Product, Offer, TargetAudience,
)
from .blueprint import GrowthBlueprint, BlueprintAction, BlueprintMilestone
from .campaign import Campaign, CampaignObjective
from .platform import PlatformConnection, MetaConnection, GoogleConnection
from .creative import CreativeSet, CreativeAsset
from .tracking import TrackingConfiguration
from .health import HealthScore, Recommendation
from .daily_metric import DailyMetric

__all__ = [
    "Base", "TimestampMixin", "UUIDMixin",
    "Organization", "User", "OrganizationMember", "Subscription",
    "Business", "BusinessProfile", "BusinessDNA", "BusinessGoal",
    "BusinessLocation", "Product", "Offer", "TargetAudience",
    "GrowthBlueprint", "BlueprintAction", "BlueprintMilestone",
    "Campaign", "CampaignObjective",
    "PlatformConnection", "MetaConnection", "GoogleConnection",
    "CreativeSet", "CreativeAsset",
    "TrackingConfiguration",
    "HealthScore", "Recommendation",
    "DailyMetric",
]
