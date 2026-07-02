"""
Organization, User, and Subscription models.

These are the top-level entities that own all other domain objects.
"""

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import SubscriptionTier, UserRole

if TYPE_CHECKING:
    from .business import Business


class Organization(UUIDMixin, TimestampMixin, Base):
    """
    Top-level entity representing a customer organization.

    An Organization owns all business data, campaigns, and settings.
    Every user belongs to at least one organization.
    """
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    website_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    members: Mapped[List["OrganizationMember"]] = relationship(
        back_populates="organization", cascade="all, delete-orphan"
    )
    businesses: Mapped[List["Business"]] = relationship(
        back_populates="organization", cascade="all, delete-orphan"
    )
    subscriptions: Mapped[List["Subscription"]] = relationship(
        back_populates="organization", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Organization {self.name} ({self.slug})>"


class User(UUIDMixin, TimestampMixin, Base):
    """
    A user account in the system.

    Users can belong to multiple organizations with different roles.
    """
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    organization_memberships: Mapped[List["OrganizationMember"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def __repr__(self) -> str:
        return f"<User {self.email}>"


class OrganizationMember(UUIDMixin, TimestampMixin, Base):
    """
    Association table linking users to organizations with roles.

    Enables multi-tenant access control.
    """
    __tablename__ = "organization_members"
    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", name="uq_org_user"),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    role: Mapped[UserRole] = mapped_column(
        String(20), default=UserRole.MEMBER, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="members")
    user: Mapped["User"] = relationship(back_populates="organization_memberships")

    def __repr__(self) -> str:
        return f"<OrgMember {self.user_id} @ {self.organization_id} ({self.role})>"


class Subscription(UUIDMixin, TimestampMixin, Base):
    """
    Subscription plan for an organization.

    Tracks billing tier, feature access, and usage limits.
    Uses generic payment provider fields to avoid vendor lock-in.
    """
    __tablename__ = "subscriptions"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, index=True
    )
    tier: Mapped[SubscriptionTier] = mapped_column(
        String(20), default=SubscriptionTier.FREE, nullable=False
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    payment_provider: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True  # "stripe", "paddle", "lemon_squeezy", etc.
    )
    provider_subscription_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    provider_customer_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )
    max_users: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    max_businesses: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    max_campaigns: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    features: Mapped[Optional[dict]] = mapped_column(
        # JSON column for feature flags
        type_=Text, nullable=True
    )

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="subscriptions")

    def __repr__(self) -> str:
        return f"<Subscription {self.tier} for {self.organization_id}>"