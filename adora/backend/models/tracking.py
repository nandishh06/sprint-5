"""
Tracking configuration model.

Represents conversion tracking setup for a campaign.
"""

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import TrackingMethod

if TYPE_CHECKING:
    from .campaign import Campaign


class TrackingConfiguration(UUIDMixin, TimestampMixin, Base):
    """
    Tracking configuration for a campaign.

    Defines how conversions are tracked, which platform pixel/API is used,
    and the verification status. Per-event configuration is Phase 2.
    """
    __tablename__ = "tracking_configurations"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    platform: Mapped[str] = mapped_column(
        String(20), nullable=False  # "meta", "google", etc.
    )
    tracking_method: Mapped[TrackingMethod] = mapped_column(
        String(30), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    config: Mapped[Optional[dict]] = mapped_column(
        # JSON: platform-specific tracking configuration (pixel ID, CAPI token, etc.)
        type_=Text, nullable=True
    )
    last_tested_at: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="tracking_configs")

    def __repr__(self) -> str:
        return f"<TrackingConfiguration {self.platform} ({self.tracking_method})>"