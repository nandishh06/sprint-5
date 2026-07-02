"""
Platform connection models.

These models represent connections to advertising platforms
(Meta, Google, etc.) and store authentication credentials
and connection metadata.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import PlatformConnectionStatus, PlatformType

if TYPE_CHECKING:
    from .business import Business


class PlatformConnection(UUIDMixin, TimestampMixin, Base):
    """
    A connection to an advertising platform.

    Stores OAuth tokens, account IDs, and connection status.
    Each business can have multiple platform connections.
    """
    __tablename__ = "platform_connections"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    platform: Mapped[PlatformType] = mapped_column(
        String(20), nullable=False
    )
    status: Mapped[PlatformConnectionStatus] = mapped_column(
        String(20), default=PlatformConnectionStatus.PENDING, nullable=False
    )
    account_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # Platform account ID
    )
    account_name: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    access_token: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # Encrypted OAuth token
    )
    refresh_token: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # Encrypted refresh token
    )
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    platform_user_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    platform_metadata: Mapped[Optional[dict]] = mapped_column(
        # JSON: platform-specific metadata
        type_=Text, nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="platform_connections")
    meta_config: Mapped[Optional["MetaConnection"]] = relationship(
        back_populates="platform_connection", uselist=False, cascade="all, delete-orphan"
    )
    google_config: Mapped[Optional["GoogleConnection"]] = relationship(
        back_populates="platform_connection", uselist=False, cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<PlatformConnection {self.platform} ({self.status})>"


class MetaConnection(UUIDMixin, TimestampMixin, Base):
    """
    Meta-specific connection details.

    Stores Meta Business Manager, ad account, and page information.
    """
    __tablename__ = "meta_connections"

    platform_connection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("platform_connections.id"),
        nullable=False, unique=True, index=True
    )
    business_manager_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    ad_account_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # "act_xxxxxxxxx"
    )
    page_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pixel_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    catalog_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    app_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_page_connected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_pixel_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_capi_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    emq_score: Mapped[Optional[float]] = mapped_column(
        # Event Match Quality score (0-10)
        type_=None, nullable=True
    )

    # Relationships
    platform_connection: Mapped["PlatformConnection"] = relationship(
        back_populates="meta_config"
    )

    def __repr__(self) -> str:
        return f"<MetaConnection ad_account={self.ad_account_id}>"


class GoogleConnection(UUIDMixin, TimestampMixin, Base):
    """
    Google-specific connection details.

    Stores Google Ads account, Google Analytics, and Tag Manager info.
    """
    __tablename__ = "google_connections"

    platform_connection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("platform_connections.id"),
        nullable=False, unique=True, index=True
    )
    customer_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # "xxx-xxx-xxxx"
    )
    manager_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # MCC account ID
    )
    ga4_property_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    gtm_container_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    conversion_tracking_active: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    enhanced_conversions_active: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    consent_mode_active: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    # Relationships
    platform_connection: Mapped["PlatformConnection"] = relationship(
        back_populates="google_config"
    )

    def __repr__(self) -> str:
        return f"<GoogleConnection customer_id={self.customer_id}>"