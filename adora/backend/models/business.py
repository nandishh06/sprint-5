"""
Business domain models.

These are the core entities that represent the business being served.
The Business Intelligence engine starts here.
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, Float, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import BusinessGoalCategory, BusinessMaturity, IndustryType, OfferType

if TYPE_CHECKING:
    from .organization import Organization
    from .blueprint import GrowthBlueprint
    from .campaign import Campaign
    from .platform import PlatformConnection


class Business(UUIDMixin, TimestampMixin, Base):
    """
    A business entity being served by Adora.

    This is the central entity — every workflow begins here.
    Adora understands the business before recommending anything.
    """
    __tablename__ = "businesses"

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    website_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    industry: Mapped[IndustryType] = mapped_column(
        String(50), nullable=False, index=True
    )
    sub_industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    maturity: Mapped[BusinessMaturity] = mapped_column(
        String(20), default=BusinessMaturity.STARTUP, nullable=False
    )
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="businesses")
    profile: Mapped[Optional["BusinessProfile"]] = relationship(
        back_populates="business", uselist=False, cascade="all, delete-orphan"
    )
    dna: Mapped[Optional["BusinessDNA"]] = relationship(
        back_populates="business", uselist=False, cascade="all, delete-orphan"
    )
    goals: Mapped[List["BusinessGoal"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    locations: Mapped[List["BusinessLocation"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    products: Mapped[List["Product"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    offers: Mapped[List["Offer"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    target_audiences: Mapped[List["TargetAudience"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    blueprints: Mapped[List["GrowthBlueprint"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    campaigns: Mapped[List["Campaign"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )
    platform_connections: Mapped[List["PlatformConnection"]] = relationship(
        back_populates="business", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Business {self.name} ({self.industry})>"


class BusinessProfile(UUIDMixin, TimestampMixin, Base):
    """
    Extended profile information for a business (1:1 with Business).

    Captures the details gathered during onboarding.
    """
    __tablename__ = "business_profiles"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, unique=True, index=True
    )
    business_phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    business_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    business_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    year_established: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    employee_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    average_order_value: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    customer_lifetime_value: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    monthly_revenue: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    current_ad_spend: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    has_website: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_ecommerce: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    social_media_links: Mapped[Optional[dict]] = mapped_column(
        # JSON: {"instagram": "...", "facebook": "...", "tiktok": "..."}
        type_=Text, nullable=True
    )
    onboarding_completed: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    onboarding_step: Mapped[str] = mapped_column(
        String(50), default="started", nullable=False
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="profile")

    def __repr__(self) -> str:
        return f"<BusinessProfile for {self.business_id}>"


class BusinessDNA(UUIDMixin, TimestampMixin, Base):
    """
    Brand DNA profile extracted during business intelligence (1:1 with Business).

    Based on the Brand DNA Template from references/brand-dna-template.md.
    Stores voice axes, brand values, colors, typography, imagery, and aesthetic
    in a single JSON column for flexibility.
    """
    __tablename__ = "business_dna"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, unique=True, index=True
    )
    schema_version: Mapped[str] = mapped_column(
        String(10), default="1.0", nullable=False
    )
    extracted_at: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601 timestamp
    )
    voice_profile: Mapped[Optional[dict]] = mapped_column(
        # JSON: {"formal_casual": 7, "rational_emotional": 4, "descriptors": [...], "brand_values": [...]}
        type_=Text, nullable=True
    )
    full_dna: Mapped[Optional[dict]] = mapped_column(
        # JSON: Complete brand DNA extraction (colors, typography, imagery, aesthetic)
        type_=Text, nullable=True
    )
    extraction_confidence: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True  # "high", "medium", "low"
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="dna")

    def __repr__(self) -> str:
        return f"<BusinessDNA for {self.business_id}>"


class BusinessGoal(UUIDMixin, TimestampMixin, Base):
    """
    A business goal defined by the business owner.

    Goals drive the Growth Blueprint and campaign strategy.
    """
    __tablename__ = "business_goals"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    category: Mapped[BusinessGoalCategory] = mapped_column(
        String(30), nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    target_value: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    target_metric: Mapped[Optional[str]] = mapped_column(
        String(100), nullable=True  # e.g., "monthly_leads", "roas", "cpa"
    )
    deadline: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601 date
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_achieved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="goals")

    def __repr__(self) -> str:
        return f"<BusinessGoal {self.category}: {self.description[:50]}>"


class BusinessLocation(UUIDMixin, TimestampMixin, Base):
    """
    A physical location of the business.

    Important for local service businesses and geo-targeting.
    """
    __tablename__ = "business_locations"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line1: Mapped[str] = mapped_column(String(255), nullable=False)
    address_line2: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    country: Mapped[str] = mapped_column(String(100), default="US", nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    service_radius_km: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    business_hours: Mapped[Optional[dict]] = mapped_column(
        # JSON: {"monday": {"open": "09:00", "close": "18:00"}, ...}
        type_=Text, nullable=True
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="locations")

    def __repr__(self) -> str:
        return f"<BusinessLocation {self.name}, {self.city}>"


class Product(UUIDMixin, TimestampMixin, Base):
    """
    A product or service offered by the business.

    Used for campaign targeting, creative generation, and catalog sales.
    """
    __tablename__ = "products"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    price: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    sku: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    product_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    attributes: Mapped[Optional[dict]] = mapped_column(
        # JSON for flexible product attributes (color, size, etc.)
        type_=Text, nullable=True
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="products")

    def __repr__(self) -> str:
        return f"<Product {self.name}>"


class Offer(UUIDMixin, TimestampMixin, Base):
    """
    A promotional offer or deal for the business.

    Offers are key components of ad creative and campaign strategy.
    """
    __tablename__ = "offers"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    offer_type: Mapped[OfferType] = mapped_column(
        String(30), nullable=False
    )
    discount_value: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True  # e.g., "20%", "$10 off"
    )
    promo_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    start_date: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    end_date: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    terms: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="offers")

    def __repr__(self) -> str:
        return f"<Offer {self.title}>"


class TargetAudience(UUIDMixin, TimestampMixin, Base):
    """
    A target audience segment for the business.

    Defines who the business wants to reach with their marketing.
    Audience attributes are stored in a single JSON column for flexibility.
    """
    __tablename__ = "target_audiences"

    business_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("businesses.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    age_range_min: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    age_range_max: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    gender: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    audience_data: Mapped[Optional[dict]] = mapped_column(
        # JSON: {"interests": [...], "locations": [...], "pain_points": [...],
        #        "aspirations": [...], "behaviors": [...]}
        type_=Text, nullable=True
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    platform_audience_id: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # ID from platform (Meta/Google)
    )

    # Relationships
    business: Mapped["Business"] = relationship(back_populates="target_audiences")

    def __repr__(self) -> str:
        return f"<TargetAudience {self.name}>"