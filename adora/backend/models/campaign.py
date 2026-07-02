"""
Campaign and CampaignObjective models.

Campaigns are the executable marketing initiatives created by Adora.
They bridge the Growth Blueprint with platform-specific execution.
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, ForeignKey, Numeric, String, Text, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import CampaignObjectiveType, CampaignStatus, BiddingStrategy, PlatformType

if TYPE_CHECKING:
    from .business import Business
    from .blueprint import GrowthBlueprint
    from .creative import CreativeSet
    from .tracking import TrackingConfiguration
    from .health import HealthScore, Recommendation
    from .daily_metric import DailyMetric


class Campaign(UUIDMixin, TimestampMixin, Base):
    """
    A marketing campaign managed by Adora.

    Campaigns are the executable units that map to platform campaigns
    (Meta ad campaigns, Google campaigns, etc.). They carry the strategy
    from the Growth Blueprint into execution.
    """
    __tablename__ = "campaigns"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    blueprint_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("growth_blueprints.id"), nullable=True, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[CampaignStatus] = mapped_column(
        String(20), default=CampaignStatus.DRAFT, nullable=False
    )
    objective: Mapped[CampaignObjectiveType] = mapped_column(
        String(20), nullable=False
    )
    platform: Mapped[PlatformType] = mapped_column(
        String(20), nullable=False
    )
    platform_campaign_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # ID from the ad platform
    )
    bidding_strategy: Mapped[BiddingStrategy] = mapped_column(
        String(30), default=BiddingStrategy.LOWEST_COST, nullable=False
    )
    daily_budget: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    lifetime_budget: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    start_date: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    end_date: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    target_cpa: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    target_roas: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    platform_settings: Mapped[Optional[dict]] = mapped_column(
        # JSON: platform-specific settings (replaces CampaignSetting table)
        type_=Text, nullable=True
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="campaigns")
    blueprint: Mapped[Optional["GrowthBlueprint"]] = relationship(
        back_populates="campaigns"
    )
    objectives: Mapped[List["CampaignObjective"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )
    creative_sets: Mapped[List["CreativeSet"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )
    tracking_configs: Mapped[List["TrackingConfiguration"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )
    health_scores: Mapped[List["HealthScore"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )
    recommendations: Mapped[List["Recommendation"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )
    daily_metrics: Mapped[List["DailyMetric"]] = relationship(
        back_populates="campaign", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Campaign {self.name} ({self.objective}) [{self.status}]>"


class CampaignObjective(UUIDMixin, TimestampMixin, Base):
    """
    A specific objective for a campaign with tracking targets.

    Objectives define what success looks like for this campaign.
    """
    __tablename__ = "campaign_objectives"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    metric: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # "cpa", "roas", "ctr", "cvr", "cpl", "impressions", "clicks"
    target_value: Mapped[float] = mapped_column(Float, nullable=False)
    current_value: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_achieved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="objectives")

    def __repr__(self) -> str:
        return f"<CampaignObjective {self.metric} = {self.target_value}>"