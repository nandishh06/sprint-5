"""
DailyMetric model for campaign performance data.

Stores daily aggregated metrics synced from ad platforms.
This is the only metrics model needed for Phase 1.
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Float, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .campaign import Campaign


class DailyMetric(UUIDMixin, TimestampMixin, Base):
    """
    Daily aggregated metrics for a campaign.

    Provides time-series data for trend analysis, health scoring,
    and reporting. This is the primary data source for the
    Growth Health engine.
    """
    __tablename__ = "daily_metrics"
    __table_args__ = (
        # Composite index for time-series queries: "get metrics for campaign X by date range"
        UniqueConstraint("campaign_id", "date", name="uq_campaign_date"),
    )

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    date: Mapped[str] = mapped_column(String(10), nullable=False)  # "YYYY-MM-DD"
    impressions: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    clicks: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    spend: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    conversions: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    conversion_value: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    ctr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cpc: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cpa: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    roas: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    frequency: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    reach: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    data_source: Mapped[str] = mapped_column(
        String(20), default="platform", nullable=False
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="daily_metrics")

    def __repr__(self) -> str:
        return f"<DailyMetric {self.date} for campaign {self.campaign_id}>"