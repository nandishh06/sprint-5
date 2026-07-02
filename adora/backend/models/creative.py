"""
Creative asset models.

These models represent ad creatives (images, videos, copy) that
are used in campaigns. The Creative Intelligence engine generates
and optimizes these.
"""

import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import CreativeFormat, CreativeStatus

if TYPE_CHECKING:
    from .campaign import Campaign


class CreativeSet(UUIDMixin, TimestampMixin, Base):
    """
    A set of creatives grouped for a campaign.

    Campaigns use creative sets to organize ad variations.
    Maps to ad sets or asset groups on platforms.
    """
    __tablename__ = "creative_sets"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    platform_ad_set_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # Platform ad set ID
    )
    status: Mapped[CreativeStatus] = mapped_column(
        String(20), default=CreativeStatus.DRAFT, nullable=False
    )
    headline: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    primary_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    call_to_action: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    display_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    final_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="creative_sets")
    assets: Mapped[List["CreativeAsset"]] = relationship(
        back_populates="creative_set", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<CreativeSet {self.name}>"


class CreativeAsset(UUIDMixin, TimestampMixin, Base):
    """
    An individual creative asset (image, video, or copy).

    Stores the asset file, platform-specific metadata, and
    generation parameters.
    """
    __tablename__ = "creative_assets"

    creative_set_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("creative_sets.id"), nullable=False, index=True
    )
    format: Mapped[CreativeFormat] = mapped_column(
        String(20), nullable=False
    )
    status: Mapped[CreativeStatus] = mapped_column(
        String(20), default=CreativeStatus.DRAFT, nullable=False
    )
    asset_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # "image", "video", "headline", "description", "cta"
    file_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True  # URL to the asset file
    )
    file_path: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True  # Local file path
    )
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    width: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    height: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    platform_asset_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # Asset ID on the platform
    )
    content: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # For text assets: headline, description, etc.
    )
    generation_prompt: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # The prompt used to generate this asset
    )
    performance_score: Mapped[Optional[float]] = mapped_column(
        type_=None, nullable=True  # AI-predicted performance
    )
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    asset_metadata: Mapped[Optional[dict]] = mapped_column(
        # JSON: generation parameters, style attributes
        type_=Text, nullable=True
    )

    # Relationships
    creative_set: Mapped["CreativeSet"] = relationship(back_populates="assets")

    def __repr__(self) -> str:
        return f"<CreativeAsset {self.asset_type} ({self.format})>"


class Creative(UUIDMixin, TimestampMixin, Base):
    """
    A complete creative concept combining multiple assets.

    Represents a full ad creative idea that can be rendered
    across platforms (e.g., a video + headline + description + CTA).
    """
    __tablename__ = "creatives"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[CreativeStatus] = mapped_column(
        String(20), default=CreativeStatus.DRAFT, nullable=False
    )
    concept: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # Description of the creative concept
    )
    brand_voice_profile: Mapped[Optional[dict]] = mapped_column(
        # JSON: voice axes used for this creative
        type_=Text, nullable=True
    )
    target_audience_description: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )
    platforms: Mapped[Optional[list]] = mapped_column(
        # JSON array of target platforms
        type_=Text, nullable=True
    )
    is_template: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    source_playbook: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # Reference to playbook used
    )

    def __repr__(self) -> str:
        return f"<Creative {self.name}>"