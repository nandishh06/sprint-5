"""
Enumerations for Adora domain models.

These enums define the constrained values used across the domain,
ensuring consistency between the knowledge layer and application code.
"""

import enum


class BusinessMaturity(str, enum.Enum):
    """Business maturity levels based on the maturity model."""
    STARTUP = "startup"
    EMERGING = "emerging"
    GROWING = "growing"
    ESTABLISHED = "established"
    SCALING = "scaling"


class IndustryType(str, enum.Enum):
    """Supported industry verticals for Phase 1."""
    FASHION = "fashion"
    JEWELRY = "jewelry"
    SKINCARE = "skincare"
    BEAUTY = "beauty"
    SALON = "salon"
    CLINIC = "clinic"
    GYM = "gym"
    LOCAL_SERVICE = "local_service"


class BusinessGoalCategory(str, enum.Enum):
    """Categories of business goals."""
    BRAND_AWARENESS = "brand_awareness"
    LEAD_GENERATION = "lead_generation"
    SALES = "sales"
    CUSTOMER_LOYALTY = "customer_loyalty"
    WEBSITE_TRAFFIC = "website_traffic"
    ENGAGEMENT = "engagement"


class PlatformType(str, enum.Enum):
    """Supported advertising platforms."""
    META = "meta"
    GOOGLE = "google"


class PlatformConnectionStatus(str, enum.Enum):
    """Status of a platform connection."""
    PENDING = "pending"
    CONNECTED = "connected"
    EXPIRED = "expired"
    REVOKED = "revoked"
    ERROR = "error"


class CampaignStatus(str, enum.Enum):
    """Status of a campaign."""
    DRAFT = "draft"
    READY = "ready"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    FAILED = "failed"


class CampaignObjectiveType(str, enum.Enum):
    """Campaign objective types aligned with platform objectives."""
    AWARENESS = "awareness"
    TRAFFIC = "traffic"
    ENGAGEMENT = "engagement"
    LEADS = "leads"
    SALES = "sales"


class BiddingStrategy(str, enum.Enum):
    """Bidding strategies aligned with platform capabilities."""
    LOWEST_COST = "lowest_cost"
    COST_CAP = "cost_cap"
    BID_CAP = "bid_cap"
    TARGET_CPA = "target_cpa"
    TARGET_ROAS = "target_roas"
    MAXIMIZE_CLICKS = "maximize_clicks"
    MAXIMIZE_CONVERSIONS = "maximize_conversions"
    MANUAL_CPC = "manual_cpc"


class CreativeFormat(str, enum.Enum):
    """Creative format types."""
    STATIC_IMAGE = "static_image"
    VIDEO = "video"
    CAROUSEL = "carousel"
    STORY = "story"
    REEL = "reel"


class CreativeStatus(str, enum.Enum):
    """Status of a creative asset."""
    DRAFT = "draft"
    GENERATING = "generating"
    READY = "ready"
    ACTIVE = "active"
    PAUSED = "paused"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class TrackingMethod(str, enum.Enum):
    """Conversion tracking methods."""
    PIXEL = "pixel"
    CAPI = "capi"
    SERVER_SIDE = "server_side"


class OfferType(str, enum.Enum):
    """Types of promotional offers."""
    PERCENTAGE_OFF = "percentage_off"
    FIXED_DISCOUNT = "fixed_discount"
    FREE_SHIPPING = "free_shipping"
    BUNDLE = "bundle"
    GIFT = "gift"
    TRIAL = "trial"


class RecommendationPriority(str, enum.Enum):
    """Priority levels for recommendations."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RecommendationStatus(str, enum.Enum):
    """Status of a recommendation."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    IMPLEMENTED = "implemented"
    DISMISSED = "dismissed"


class SubscriptionTier(str, enum.Enum):
    """Subscription tiers for the product."""
    FREE = "free"
    STARTER = "starter"
    GROWTH = "growth"
    SCALE = "scale"


class UserRole(str, enum.Enum):
    """Roles within an organization."""
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


class BlueprintStatus(str, enum.Enum):
    """Status of a growth blueprint."""
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class MetricType(str, enum.Enum):
    """Standard KPIs used across the system."""
    IMPRESSIONS = "impressions"
    CLICKS = "clicks"
    CTR = "ctr"
    CPC = "cpc"
    CPM = "cpm"
    CONVERSIONS = "conversions"
    CONVERSION_VALUE = "conversion_value"
    CPA = "cpa"
    ROAS = "roas"
    SPEND = "spend"
    REACH = "reach"
    FREQUENCY = "frequency"
    CVR = "cvr"
    CPL = "cpl"
    ENGAGEMENT = "engagement"
    IMPRESSION_SHARE = "impression_share"
    QUALITY_SCORE = "quality_score"

    @property
    def higher_is_better(self) -> bool:
        """Whether a higher value indicates better performance."""
        return self in {
            MetricType.CTR,
            MetricType.CVR,
            MetricType.ROAS,
            MetricType.REACH,
            MetricType.IMPRESSIONS,
            MetricType.CLICKS,
            MetricType.CONVERSIONS,
            MetricType.CONVERSION_VALUE,
            MetricType.ENGAGEMENT,
            MetricType.IMPRESSION_SHARE,
            MetricType.QUALITY_SCORE,
        }