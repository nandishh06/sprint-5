"""
Shared types for all Adora intelligence engines.

Provides strongly typed DecisionContext, DecisionResult, and supporting
types that every engine consumes instead of raw dictionaries.

All future engines must consume DecisionContext instead of arbitrary dicts.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DecisionContext:
    """
    Standardized input context for every intelligence engine decision.

    Encapsulates business profile, DNA, maturity, audience, budget,
    and other contextual data that engines need for decision-making.

    Every future engine (Platform Intelligence, Creative Intelligence,
    Growth Health, Execution) must consume DecisionContext.
    """

    # ── Business Profile ──────────────────────────────────────────
    business_name: str = ""
    industry: str = ""
    sub_industry: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    social_media: Dict[str, str] = field(default_factory=dict)
    location: Optional[str] = None
    operating_region: Optional[str] = None

    # ── Business Intelligence ─────────────────────────────────────
    growth_goal: str = ""
    target_market: str = ""
    brand_positioning: str = ""
    business_identity: str = ""
    communication_style: str = ""
    brand_voice: str = ""
    audience_type: str = "B2C"
    audience_intent: str = ""
    business_strengths: List[str] = field(default_factory=list)
    potential_weaknesses: List[str] = field(default_factory=list)
    estimated_complexity: str = "moderate"

    # ── Budget & Maturity ─────────────────────────────────────────
    budget_tier: Optional[str] = None
    maturity_level: str = "beginner"
    maturity_label: str = "Beginner"
    marketing_channels: List[str] = field(default_factory=list)

    # ── Confidence ────────────────────────────────────────────────
    confidence_score: float = 0.0

    # ── Factory ───────────────────────────────────────────────────
    @classmethod
    def from_bi_result(cls, bi_result: Any) -> "DecisionContext":
        """Build a DecisionContext from a Business Intelligence result.

        Accepts any object with the expected attributes, allowing this
        to work with both Pydantic models and dataclasses.
        """
        profile = getattr(bi_result, "business_profile", None) or getattr(bi_result, "profile", None)
        dna = getattr(bi_result, "business_dna", None) or getattr(bi_result, "dna", None)
        maturity = getattr(bi_result, "business_maturity", None) or getattr(bi_result, "maturity", None)

        return cls(
            # Profile
            business_name=getattr(profile, "business_name", ""),
            industry=getattr(profile, "industry", ""),
            sub_industry=getattr(profile, "sub_industry", None),
            description=getattr(profile, "description", None),
            website=getattr(profile, "website", None),
            social_media=getattr(profile, "social_media", {}),
            location=getattr(profile, "location", None),
            operating_region=getattr(profile, "operating_region", None),
            # DNA
            growth_goal=getattr(dna, "growth_goal", ""),
            target_market=getattr(dna, "target_market", ""),
            brand_positioning=getattr(dna, "brand_positioning", ""),
            business_identity=getattr(dna, "business_identity", ""),
            communication_style=getattr(dna, "communication_style", ""),
            brand_voice=getattr(dna, "brand_voice", ""),
            audience_type=getattr(dna, "audience_type", "B2C"),
            audience_intent=getattr(dna, "audience_intent", ""),
            business_strengths=getattr(dna, "business_strengths", []),
            potential_weaknesses=getattr(dna, "potential_weaknesses", []),
            estimated_complexity=getattr(dna, "estimated_complexity", "moderate"),
            # Maturity
            budget_tier=getattr(profile, "budget_tier", None),
            maturity_level=getattr(maturity, "level", "beginner"),
            maturity_label=getattr(maturity, "label", "Beginner"),
            marketing_channels=getattr(profile, "marketing_channels", []),
            # Confidence
            confidence_score=getattr(bi_result, "confidence_score", 0.0),
        )


@dataclass
class Recommendation:
    """A generic recommendation produced by any engine."""
    title: str
    description: str
    priority: int = 1  # 1-5 (1=highest)
    category: str = ""  # e.g. "platform", "budget", "creative", "tracking"
    effort: str = "medium"  # "low", "medium", "high"
    impact: str = "medium"  # "low", "medium", "high"
    confidence: float = 0.5


@dataclass
class Score:
    """A scored evaluation with rationale."""
    value: float = 0.0        # 0.0 to 1.0
    rationale: str = ""
    confidence: float = 0.5    # 0.0 to 1.0
    weight: float = 1.0        # 0.0 to 1.0


@dataclass
class RiskAssessment:
    """A risk assessment result."""
    risk: str
    likelihood: str = "medium"  # "low", "medium", "high"
    impact: str = "medium"      # "low", "medium", "high"
    mitigation: str = ""


@dataclass
class PlatformScore:
    """Evaluation of a single advertising platform."""
    platform: str
    score: float = 0.0
    confidence: float = 0.0
    rationale: str = ""
    rank: int = 0


@dataclass
class BudgetAllocationResult:
    """Budget allocation result for a single platform."""
    platform: str
    share: str = "0%"
    rank: int = 0
    expected_cpa: Optional[str] = None
    expected_roas: Optional[str] = None
    reasoning: str = ""
