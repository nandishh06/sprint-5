"""
Marketing Knowledge — Knowledge interface for marketing decision-making.

All engines consume marketing knowledge through this abstraction.
Currently returns structured data from static sources populated from
reference material. Future versions will load from knowledge/ files.

This enforces the architectural principle:
  "Never hardcode marketing knowledge inside Python if it belongs
   inside the knowledge layer."
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class PlatformProfile:
    """Characteristics and benchmarks for an advertising platform."""
    name: str
    full_name: str
    ideal_objectives: List[str]
    targeting_strengths: List[str]
    setup_effort: str  # "low", "medium", "high"
    min_monthly_budget_usd: int
    min_daily_budget_usd: int
    strengths: List[str]
    weaknesses: List[str]
    saturation_signals: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IndustryBenchmarks:
    """Benchmark KPIs for an industry on a specific platform."""
    platform: str
    industry: str
    cpc_range: Optional[tuple] = None
    cpm_range: Optional[tuple] = None
    ctr_range: Optional[tuple] = None
    cvr_range: Optional[tuple] = None
    cpa_range: Optional[tuple] = None
    cpl_value: Optional[float] = None
    roas_benchmark: Optional[float] = None
    notes: str = ""


@dataclass
class PlatformRanking:
    """Ranked platform recommendation for an industry."""
    platform: str
    priority: int
    objective: str
    effort: str
    budget_share: str
    rationale: str


class MarketingKnowledge:
    """
    Marketing knowledge interface.

    Provides benchmarks, platform characteristics, budget rules, and
    strategic frameworks for marketing decision-making.

    Currently uses static data extracted from references/ material.
    When knowledge/ datasets are populated, this will load from those files.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_data()
        return cls._instance

    # ── Platform Profiles ───────────────────────────────────────────

    PLATFORM_PROFILES: Dict[str, PlatformProfile] = {}

    # ── Industry Platform Rankings ──────────────────────────────────

    INDUSTRY_PLATFORM_RANKINGS: Dict[str, List[Dict[str, Any]]] = {}

    # ── Benchmarks ──────────────────────────────────────────────────

    BENCHMARKS: Dict[str, Dict[str, IndustryBenchmarks]] = {}

    # ── Budget Rules ────────────────────────────────────────────────

    BUDGET_RULES: Dict[str, Any] = {}

    # ── Strategy Frameworks ─────────────────────────────────────────

    STRATEGY_FRAMEWORKS: Dict[str, str] = {}

    # ── Maturity Outcome Templates ──────────────────────────────────

    MATURITY_OUTCOMES: Dict[str, Dict[str, str]] = {}

    # ── Growth Goals ────────────────────────────────────────────────

    GOAL_MAPPINGS: Dict[str, str] = {}

    def _init_data(self) -> None:
        """Initialize all marketing knowledge from static data.

        Future: load these from knowledge/datasets/ and knowledge/marketing/
        files when they are populated.
        """
        self._init_platform_profiles()
        self._init_industry_rankings()
        self._init_benchmarks()
        self._init_budget_rules()
        self._init_strategy_frameworks()
        self._init_maturity_outcomes()
        self._init_industry_risks()
        self._init_goal_mappings()

    # ── Platform Profiles ───────────────────────────────────────────

    def _init_platform_profiles(self) -> None:
        self.PLATFORM_PROFILES = {
            "google": PlatformProfile(
                name="google",
                full_name="Google Ads",
                ideal_objectives=["leads", "sales", "traffic"],
                targeting_strengths=["search intent", "local", "remarketing"],
                setup_effort="medium",
                min_monthly_budget_usd=1000,
                min_daily_budget_usd=33,
                strengths=[
                    "Highest purchase intent traffic",
                    "Scale with Smart Bidding",
                    "Local Services Ads for service businesses",
                ],
                weaknesses=[
                    "High CPC for competitive industries",
                    "Requires 15+ conversions/month for Smart Bidding",
                    "Limited creative formats vs social platforms",
                ],
                saturation_signals={
                    "signal": "impression_share",
                    "threshold": 80,
                    "action": "Diminishing returns; diversify to other platforms",
                },
            ),
            "meta": PlatformProfile(
                name="meta",
                full_name="Meta Ads (Facebook + Instagram)",
                ideal_objectives=["awareness", "traffic", "engagement", "leads", "sales"],
                targeting_strengths=["interest", "lookalike", "retargeting", "demographic"],
                setup_effort="low",
                min_monthly_budget_usd=600,
                min_daily_budget_usd=20,
                strengths=[
                    "Best visual discovery platform",
                    "Strong retargeting capabilities",
                    "Advantage+ creative automation",
                ],
                weaknesses=[
                    "Creative fatigue within 2-4 weeks",
                    "CPM rising YoY (+10%)",
                    "Learning phase requires 50 conversions/week per ad set",
                ],
                saturation_signals={
                    "signal": "frequency_7day",
                    "threshold": 4.0,
                    "action": "Audience exhausted; refresh creative or expand targeting",
                },
            ),
            "instagram": PlatformProfile(
                name="instagram",
                full_name="Instagram (Meta)",
                ideal_objectives=["awareness", "engagement", "sales"],
                targeting_strengths=["visual", "storytelling", "influencer"],
                setup_effort="low",
                min_monthly_budget_usd=600,
                min_daily_budget_usd=20,
                strengths=[
                    "Highest engagement rates across platforms",
                    "Strong brand discovery and visual storytelling",
                    "Deep integration with Meta infrastructure",
                ],
                weaknesses=[
                    "Creative refresh required frequently",
                    "Limited direct response vs search platforms",
                    "Algorithm changes can impact organic reach",
                ],
                saturation_signals={
                    "signal": "frequency",
                    "threshold": 3.0,
                    "action": "Creative fatigue; rotate creative assets",
                },
            ),
            "tiktok": PlatformProfile(
                name="tiktok",
                full_name="TikTok Ads",
                ideal_objectives=["awareness", "engagement", "sales"],
                targeting_strengths=["interest", "behavioral", "lookalike"],
                setup_effort="medium",
                min_monthly_budget_usd=300,
                min_daily_budget_usd=50,
                strengths=[
                    "Lowest CPM across platforms ($4.26 avg)",
                    "High organic reach potential",
                    "Rapid audience growth and discovery",
                ],
                weaknesses=[
                    "Short creative lifespan (7-10 days)",
                    "Lower CVR than Meta/Google",
                    "Limited targeting granularity",
                ],
                saturation_signals={
                    "signal": "frequency",
                    "threshold": 3.0,
                    "action": "Creative fatigue; replace assets",
                },
            ),
            "pinterest": PlatformProfile(
                name="pinterest",
                full_name="Pinterest Ads",
                ideal_objectives=["traffic", "sales", "awareness"],
                targeting_strengths=["visual search", "intent-based", "lookalike"],
                setup_effort="medium",
                min_monthly_budget_usd=500,
                min_daily_budget_usd=17,
                strengths=[
                    "Strong purchase intent (visual search engine)",
                    "Long content lifespan (months vs days)",
                    "High-intent female-skewed audience",
                ],
                weaknesses=[
                    "Smaller audience than Meta/TikTok",
                    "Limited ad formats",
                    "Not suitable for all industries",
                ],
                saturation_signals={},
            ),
            "youtube": PlatformProfile(
                name="youtube",
                full_name="YouTube Ads",
                ideal_objectives=["awareness", "traffic", "sales"],
                targeting_strengths=["interest", "remarketing", "demographic"],
                setup_effort="high",
                min_monthly_budget_usd=1000,
                min_daily_budget_usd=33,
                strengths=[
                    "Deep audience engagement",
                    "Strong brand safety and trust",
                    "75% of ad spend now on CTV",
                ],
                weaknesses=[
                    "High production cost for video creative",
                    "Longer learning phase",
                    "CPM can be high for competitive categories",
                ],
                saturation_signals={},
            ),
            "nextdoor": PlatformProfile(
                name="nextdoor",
                full_name="Nextdoor Ads",
                ideal_objectives=["awareness", "leads"],
                targeting_strengths=["hyperlocal", "neighborhood"],
                setup_effort="low",
                min_monthly_budget_usd=200,
                min_daily_budget_usd=7,
                strengths=[
                    "Hyper-local targeting to specific neighborhoods",
                    "High trust environment",
                    "Low competition and low CPMs",
                ],
                weaknesses=[
                    "Small audience scale",
                    "Limited ad formats and optimization",
                    "Best for local service businesses only",
                ],
                saturation_signals={},
            ),
        }

    # ── Industry Rankings ───────────────────────────────────────────

    def _init_industry_rankings(self) -> None:
        self.INDUSTRY_PLATFORM_RANKINGS = {
            "fashion": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "50-60%"},
                {"platform": "pinterest", "objective": "traffic", "effort": "medium", "share": "25-30%"},
                {"platform": "tiktok", "objective": "engagement", "effort": "medium", "share": "15-20%"},
            ],
            "jewelry": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "50-60%"},
                {"platform": "pinterest", "objective": "traffic", "effort": "medium", "share": "25-30%"},
                {"platform": "facebook", "objective": "sales", "effort": "medium", "share": "15-20%"},
            ],
            "skincare": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "50-60%"},
                {"platform": "tiktok", "objective": "engagement", "effort": "medium", "share": "25-30%"},
                {"platform": "youtube", "objective": "traffic", "effort": "high", "share": "10-15%"},
            ],
            "beauty": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "50-60%"},
                {"platform": "tiktok", "objective": "engagement", "effort": "medium", "share": "25-30%"},
                {"platform": "youtube", "objective": "traffic", "effort": "high", "share": "10-15%"},
            ],
            "salon": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "40-50%"},
                {"platform": "facebook", "objective": "leads", "effort": "low", "share": "30-40%"},
                {"platform": "google", "objective": "leads", "effort": "medium", "share": "20-30%"},
            ],
            "clinic": [
                {"platform": "google", "objective": "leads", "effort": "medium", "share": "40-50%"},
                {"platform": "facebook", "objective": "leads", "effort": "medium", "share": "30-40%"},
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "15-20%"},
            ],
            "gym": [
                {"platform": "instagram", "objective": "awareness", "effort": "low", "share": "40-50%"},
                {"platform": "facebook", "objective": "leads", "effort": "low", "share": "30-40%"},
                {"platform": "tiktok", "objective": "engagement", "effort": "medium", "share": "15-20%"},
            ],
            "local_service": [
                {"platform": "google", "objective": "leads", "effort": "medium", "share": "50-60%"},
                {"platform": "facebook", "objective": "leads", "effort": "low", "share": "25-30%"},
                {"platform": "nextdoor", "objective": "awareness", "effort": "low", "share": "10-15%"},
            ],
        }

    # ── Benchmarks ──────────────────────────────────────────────────

    def _init_benchmarks(self) -> None:
        """Initialize benchmark data.

        Sources: WordStream/LocaliQ 2025, Triple Whale 2025, platform research.
        """
        self.BENCHMARKS = {
            "google": {
                "fashion": IndustryBenchmarks(
                    platform="google", industry="fashion",
                    cpc_range=(0.80, 2.50), ctr_range=(3.0, 6.0),
                    cvr_range=(2.0, 4.0), cpa_range=(25, 60),
                ),
                "jewelry": IndustryBenchmarks(
                    platform="google", industry="jewelry",
                    cpc_range=(1.20, 3.50), ctr_range=(4.0, 7.0),
                    cvr_range=(2.5, 5.0), cpa_range=(35, 80),
                ),
                "skincare": IndustryBenchmarks(
                    platform="google", industry="skincare",
                    cpc_range=(1.00, 3.00), ctr_range=(3.5, 6.5),
                    cvr_range=(2.0, 4.5), cpa_range=(30, 70),
                ),
                "beauty": IndustryBenchmarks(
                    platform="google", industry="beauty",
                    cpc_range=(0.90, 2.80), ctr_range=(3.0, 6.0),
                    cvr_range=(2.0, 4.0), cpa_range=(25, 65),
                ),
                "salon": IndustryBenchmarks(
                    platform="google", industry="salon",
                    cpc_range=(2.50, 6.00), ctr_range=(4.0, 7.0),
                    cvr_range=(5.0, 10.0), cpa_range=(20, 50),
                ),
                "clinic": IndustryBenchmarks(
                    platform="google", industry="clinic",
                    cpc_range=(5.00, 15.00), ctr_range=(3.5, 6.0),
                    cvr_range=(3.0, 6.0), cpa_range=(40, 100),
                ),
                "gym": IndustryBenchmarks(
                    platform="google", industry="gym",
                    cpc_range=(1.50, 4.00), ctr_range=(4.0, 7.0),
                    cvr_range=(3.0, 6.0), cpa_range=(20, 50),
                ),
                "local_service": IndustryBenchmarks(
                    platform="google", industry="local_service",
                    cpc_range=(5.00, 15.00), ctr_range=(4.5, 7.0),
                    cvr_range=(7.0, 15.0), cpa_range=(30, 90),
                    cpl_value=70.0,
                ),
            },
            "meta": {
                "fashion": IndustryBenchmarks(
                    platform="meta", industry="fashion",
                    cpc_range=(0.40, 1.20), cpm_range=(6.0, 12.0),
                    ctr_range=(0.8, 2.0), cvr_range=(2.0, 5.0),
                    cpa_range=(15, 40), roas_benchmark=2.5,
                ),
                "jewelry": IndustryBenchmarks(
                    platform="meta", industry="jewelry",
                    cpc_range=(0.60, 1.50), cpm_range=(8.0, 15.0),
                    ctr_range=(1.0, 2.5), cvr_range=(1.5, 4.0),
                    cpa_range=(25, 60), roas_benchmark=2.5,
                ),
                "skincare": IndustryBenchmarks(
                    platform="meta", industry="skincare",
                    cpc_range=(0.50, 1.40), cpm_range=(7.0, 14.0),
                    ctr_range=(0.8, 2.2), cvr_range=(2.0, 5.0),
                    cpa_range=(20, 50), roas_benchmark=2.5,
                ),
                "beauty": IndustryBenchmarks(
                    platform="meta", industry="beauty",
                    cpc_range=(0.40, 1.20), cpm_range=(6.0, 12.0),
                    ctr_range=(0.8, 2.0), cvr_range=(2.0, 5.0),
                    cpa_range=(15, 40), roas_benchmark=2.5,
                ),
                "salon": IndustryBenchmarks(
                    platform="meta", industry="salon",
                    cpc_range=(0.50, 1.50), cpm_range=(8.0, 18.0),
                    ctr_range=(1.0, 2.5), cvr_range=(4.0, 8.0),
                    cpa_range=(15, 35), roas_benchmark=2.0,
                ),
                "clinic": IndustryBenchmarks(
                    platform="meta", industry="clinic",
                    cpc_range=(0.80, 2.00), cpm_range=(15.0, 28.0),
                    ctr_range=(0.6, 1.8), cvr_range=(3.0, 6.0),
                    cpa_range=(25, 60), roas_benchmark=2.0,
                ),
                "gym": IndustryBenchmarks(
                    platform="meta", industry="gym",
                    cpc_range=(0.40, 1.20), cpm_range=(6.0, 14.0),
                    ctr_range=(0.8, 2.0), cvr_range=(3.0, 7.0),
                    cpa_range=(15, 35), roas_benchmark=2.0,
                ),
                "local_service": IndustryBenchmarks(
                    platform="meta", industry="local_service",
                    cpc_range=(0.80, 2.00), cpm_range=(12.0, 20.0),
                    ctr_range=(1.0, 2.5), cvr_range=(5.0, 10.0),
                    cpa_range=(20, 45), roas_benchmark=2.0,
                ),
            },
            "instagram": {
                "fashion": IndustryBenchmarks(
                    platform="instagram", industry="fashion",
                    ctr_range=(0.8, 2.5), cpa_range=(15, 45),
                ),
                "skincare": IndustryBenchmarks(
                    platform="instagram", industry="skincare",
                    ctr_range=(0.8, 2.5), cpa_range=(18, 50),
                ),
                "salon": IndustryBenchmarks(
                    platform="instagram", industry="salon",
                    ctr_range=(1.0, 3.0), cpa_range=(12, 35),
                ),
            },
        }

    # ── Budget Rules ────────────────────────────────────────────────

    def _init_budget_rules(self) -> None:
        self.BUDGET_RULES = {
            "tiers": {
                "starter": {
                    "monthly_range": "$500 - $2,000",
                    "daily_per_platform": "$15 - $65",
                    "note": "Focus on 1-2 high-intent platforms",
                    "recommended_strategy": "Start with one platform at minimum viable budget. Scale only after proving ROAS > 2.0.",
                    "monthly_min": 500,
                    "monthly_max": 2000,
                },
                "growth": {
                    "monthly_range": "$2,000 - $10,000",
                    "daily_per_platform": "$65 - $330",
                    "note": "Diversify across 2-3 platforms",
                    "recommended_strategy": "Distribute budget 60/30/10 across primary/secondary/experimental platforms.",
                    "monthly_min": 2000,
                    "monthly_max": 10000,
                },
                "established": {
                    "monthly_range": "$10,000 - $50,000+",
                    "daily_per_platform": "$330 - $1,650+",
                    "note": "Full-funnel strategy across all relevant platforms",
                    "recommended_strategy": "Full-funnel allocation: 40% prospecting, 40% retargeting, 20% experimental.",
                    "monthly_min": 10000,
                    "monthly_max": 50000,
                },
            },
            "distribution_rule": {
                "proven": 70,
                "growth": 20,
                "experimental": 10,
                "rule": "70% → Proven performers | 20% → Promising growth | 10% → Experiments",
            },
            "scaling_rules": {
                "max_budget_increase_pct": 20,
                "wait_days_between_increases": "3-5",
                "kill_rule": "If spend > 3x target CPA and conversions == 0, pause immediately",
                "diminishing_returns": "If CPA increased > 15% after budget increase, roll back",
            },
            "minimum_budgets": {
                "google": {"monthly": 1000, "daily": 33, "threshold": "15+ conversions/month for Smart Bidding"},
                "meta": {"monthly": 600, "daily": 20, "threshold": "50 conversions/week per ad set"},
                "tiktok": {"monthly": 300, "daily": 50, "threshold": "50 conversions in 7 days for learning"},
                "pinterest": {"monthly": 500, "daily": 17, "threshold": "N/A"},
                "youtube": {"monthly": 1000, "daily": 33, "threshold": "N/A"},
                "nextdoor": {"monthly": 200, "daily": 7, "threshold": "N/A"},
            },
        }

    # ── Strategy Frameworks ─────────────────────────────────────────

    def _init_strategy_frameworks(self) -> None:
        self.STRATEGY_FRAMEWORKS = {
            "fashion": "Visual-first brand building with seasonal collection drops",
            "jewelry": "Emotional storytelling with gift-market targeting",
            "skincare": "Education-driven content with product-focused funnels",
            "beauty": "Trend-led content with tutorial-driven conversions",
            "salon": "Local SEO and social proof with booking optimization",
            "clinic": "Trust-building content with consultation-driven funnels",
            "gym": "Community-driven marketing with trial conversion focus",
            "local_service": "Local dominance strategy with review amplification",
        }

    # ── Maturity Outcomes ───────────────────────────────────────────

    def _init_maturity_outcomes(self) -> None:
        self.MATURITY_OUTCOMES = {
            "beginner": {
                "month_1": "Establish baselines for CTR, CPA, CVR",
                "month_2": "Consistent daily conversions at target CPA",
                "month_3": "Scalable campaigns with ROAS > 2.0",
            },
            "growing": {
                "month_1": "Optimize existing campaigns for efficiency",
                "month_2": "Scale to 2+ platforms with positive ROAS",
                "month_3": "Full-funnel strategy operational",
            },
            "scaling": {
                "month_1": "Expand audience reach 2-3x",
                "month_2": "Multi-platform scaling with consistent ROAS",
                "month_3": "Advanced automation and optimization in place",
            },
            "established": {
                "month_1": "Full-funnel optimization complete",
                "month_2": "New channel experiments delivering results",
                "month_3": "Diversified portfolio with stable growth",
            },
        }

    # ── Industry Risks ─────────────────────────────────────────────

    INDUSTRY_RISKS: Dict[str, List[Dict[str, str]]] = {}

    # ── Goal Mappings ───────────────────────────────────────────────

    def _init_industry_risks(self) -> None:
        self.INDUSTRY_RISKS = {
            "local_service": [
                {
                    "risk": "Local competition may be intense in your area",
                    "likelihood": "medium", "impact": "medium",
                    "mitigation": "Differentiate on reviews, response time, and service guarantees.",
                },
                {
                    "risk": "Seasonal demand fluctuations may impact campaign consistency",
                    "likelihood": "medium", "impact": "low",
                    "mitigation": "Plan budget for off-peak seasons. Build retargeting pools during peak.",
                },
            ],
            "salon": [
                {
                    "risk": "High dependency on location — foot traffic impacts campaign ROI",
                    "likelihood": "medium", "impact": "medium",
                    "mitigation": "Target within serviceable radius. Promote booking incentives.",
                },
            ],
            "clinic": [
                {
                    "risk": "Regulatory compliance requirements may limit ad copy and targeting",
                    "likelihood": "high", "impact": "medium",
                    "mitigation": "Work with platform compliance guidelines. Use approved healthcare ad policies.",
                },
            ],
            "gym": [
                {
                    "risk": "Seasonal membership fluctuations common in fitness industry",
                    "likelihood": "medium", "impact": "medium",
                    "mitigation": "Create seasonal campaigns. Offer trial memberships for commitment-phased customers.",
                },
            ],
        }

    def _init_goal_mappings(self) -> None:
        self.GOAL_MAPPINGS = {
            ("lead", "customer", "client", "appointment"): "Lead generation and customer acquisition",
            ("sale", "revenue", "sell", "product", "order"): "Sales and revenue growth",
            ("aware", "reach", "visibility", "brand"): "Brand awareness and reach",
            ("traffic", "visit", "website"): "Website traffic and engagement",
            ("loyalty", "retain", "repeat", "return"): "Customer loyalty and retention",
            ("engage", "follow", "social", "community"): "Social media engagement and community",
        }

    # ── Public Interface ────────────────────────────────────────────

    def get_platform_profile(self, platform: str) -> Optional[PlatformProfile]:
        """Get profile and characteristics for a platform."""
        return self.PLATFORM_PROFILES.get(platform)

    def get_industry_rankings(self, industry: str) -> List[Dict[str, Any]]:
        """Get ranked platform recommendations for an industry."""
        return self.INDUSTRY_PLATFORM_RANKINGS.get(industry, [
            {"platform": "facebook", "objective": "awareness", "effort": "low", "share": "50-60%"},
            {"platform": "google", "objective": "leads", "effort": "medium", "share": "25-30%"},
        ])

    def get_benchmarks(self, platform: str, industry: str) -> Optional[IndustryBenchmarks]:
        """Get benchmark KPIs for a platform + industry combination."""
        platform_benchmarks = self.BENCHMARKS.get(platform, {})
        return platform_benchmarks.get(industry)

    def get_budget_tier(self, tier: str) -> Dict[str, Any]:
        """Get budget range and rules for a tier."""
        return self.BUDGET_RULES.get("tiers", {}).get(tier, self.BUDGET_RULES["tiers"]["starter"])

    def get_minimum_budget(self, platform: str) -> Dict[str, Any]:
        """Get minimum viable budget for a platform."""
        return self.BUDGET_RULES.get("minimum_budgets", {}).get(
            platform, {"monthly": 500, "daily": 17, "threshold": "N/A"}
        )

    def get_budget_rules(self) -> Dict[str, Any]:
        """Get all budget rules (distribution, scaling, kill rules)."""
        return self.BUDGET_RULES

    def get_strategy_framework(self, industry: str) -> str:
        """Get strategic approach for an industry."""
        return self.STRATEGY_FRAMEWORKS.get(
            industry, "Multi-channel growth with brand building"
        )

    def get_maturity_outcomes(self, level: str) -> Dict[str, str]:
        """Get projected outcomes for a maturity level."""
        return self.MATURITY_OUTCOMES.get(level, self.MATURITY_OUTCOMES["beginner"])

    def get_goal_keywords(self) -> Dict[tuple, str]:
        """Get keyword-to-goal mapping."""
        return self.GOAL_MAPPINGS

    def get_phase_schedule(self, maturity_level: str) -> Dict[str, tuple]:
        """Get phase week schedule based on maturity level."""
        schedules = {
            "beginner": {
                "foundation": (1, 3), "launch": (4, 7),
                "scale": (8, 10), "optimize": (11, 12),
            },
            "growing": {
                "foundation": (1, 2), "launch": (3, 6),
                "scale": (7, 10), "optimize": (11, 12),
            },
            "scaling": {
                "foundation": (1, 1), "launch": (2, 5),
                "scale": (6, 9), "optimize": (10, 12),
            },
            "established": {
                "foundation": (1, 1), "launch": (2, 4),
                "scale": (5, 8), "optimize": (9, 12),
            },
        }
        return schedules.get(maturity_level, schedules["beginner"])

    def get_industry_risks(self, industry: str) -> List[Dict[str, str]]:
        """Get industry-specific risks and mitigations."""
        return self.INDUSTRY_RISKS.get(industry, [])

    def get_industry_goal(self, industry: str) -> str:
        """Get primary strategic goal for an industry."""
        goals = {
            "fashion": "Build brand awareness and drive seasonal collection sales",
            "jewelry": "Capture gift-market demand and milestone purchases",
            "skincare": "Build educational content engine and recurring purchase funnel",
            "beauty": "Drive trend-led discovery and tutorial-driven conversions",
            "salon": "Generate consistent booking volume with local targeting",
            "clinic": "Build trust through content and drive consultation bookings",
            "gym": "Drive trial sign-ups and membership conversions",
            "local_service": "Dominate local search and capture urgent service demand",
        }
        return goals.get(
            industry, "Build sustainable growth engine across digital channels"
        )
