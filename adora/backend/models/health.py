"""
Health score and recommendation models.

These models represent the Growth Health system that evaluates
campaign performance and generates actionable recommendations.
"""

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin
from .enums import RecommendationPriority, RecommendationStatus

if TYPE_CHECKING:
    from .campaign import Campaign


class HealthScore(UUIDMixin, TimestampMixin, Base):
    """
    A health score evaluation for a campaign.

    The Growth Health engine produces these scores to measure
    campaign effectiveness, tracking health, creative performance, etc.
    """
    __tablename__ = "health_scores"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(
        String(30), nullable=False
    )  # "tracking", "creative", "account_structure", "audience", "budget", "overall"
    score: Mapped[float] = mapped_column(Float, nullable=False)  # 0-100
    grade: Mapped[Optional[str]] = mapped_column(
        String(1), nullable=True  # "A", "B", "C", "D", "F"
    )
    label: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True  # "Excellent", "Good", "Needs Improvement", etc.
    )
    details: Mapped[Optional[dict]] = mapped_column(
        # JSON: detailed breakdown of the score
        type_=Text, nullable=True
    )
    scored_at: Mapped[str] = mapped_column(
        String(30), nullable=False  # ISO-8601
    )
    is_latest: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # __table_args__ for composite index
    __table_args__ = (
        # Composite index for "latest score per campaign" queries
        # Added based on performance analysis: high-frequency read pattern
        None,
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="health_scores")

    def __repr__(self) -> str:
        return f"<HealthScore {self.category}: {self.score} ({self.grade})>"


class Recommendation(UUIDMixin, TimestampMixin, Base):
    """
    An actionable recommendation for a campaign.

    Recommendations are the output of the Diagnostics engine and
    Growth Health engine. They are tied to campaigns directly,
    not to audits, so they can exist independently.
    """
    __tablename__ = "recommendations"

    campaign_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("campaigns.id"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    priority: Mapped[RecommendationPriority] = mapped_column(
        String(20), nullable=False
    )
    status: Mapped[RecommendationStatus] = mapped_column(
        String(20), default=RecommendationStatus.OPEN, nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # "tracking", "creative", "budget", "audience", "bidding", "structure"
    estimated_effort: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True  # "5 min", "15 min", "1 hour", etc.
    )
    estimated_impact: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True  # "high", "medium", "low"
    )
    implemented_at: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True  # ISO-8601
    )
    confidence: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True  # 0.0-1.0 — how confident the engine was
    )
    reasoning: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True  # Full reasoning text explaining the recommendation
    )
    knowledge_source: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True  # e.g. "knowledge/marketing/benchmarks.md"
    )
    evidence: Mapped[Optional[dict]] = mapped_column(
        # JSON: metric values that triggered this recommendation
        type_=Text, nullable=True
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship(back_populates="recommendations")

    def __repr__(self) -> str:
        return f"<Recommendation {self.title} ({self.priority})>"