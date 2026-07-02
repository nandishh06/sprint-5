"""
Unit tests for the Growth Blueprint Engine and its specialized modules.

Tests each module independently and the full pipeline integration.
"""

import pytest
from datetime import datetime

from ..engines.business_intelligence import BusinessIntelligenceEngine
from ..engines.growth_blueprint import GrowthBlueprintEngine
from ..engines.growth_blueprint.validator import BlueprintValidator
from ..engines.growth_blueprint.platform_selector import PlatformSelector
from ..engines.growth_blueprint.budget_allocator import BudgetAllocator
from ..engines.growth_blueprint.milestone_builder import MilestoneBuilder
from ..engines.growth_blueprint.risk_analyzer import RiskAnalyzer
from ..engines.growth_blueprint.projection_engine import ProjectionEngine
from ..engines.growth_blueprint.action_generator import ActionGenerator
from ..core.marketing_knowledge import MarketingKnowledge
from ..schemas.onboarding import OnboardingRequest


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def knowledge():
    return MarketingKnowledge()


@pytest.fixture
def engine():
    return GrowthBlueprintEngine()


@pytest.fixture
def validator():
    return BlueprintValidator()


@pytest.fixture
def full_bi_result():
    """Generate a full BI result from real onboarding data."""
    bi = BusinessIntelligenceEngine()
    request = OnboardingRequest(
        business_name="Glow Beauty Studio",
        industry="skincare",
        business_type="DTC skincare brand",
        products_services="Organic face serums, moisturizers, and cleansers",
        business_description="Premium organic skincare brand focused on clean beauty",
        website="https://glowbeautystudio.com",
        instagram="@glowbeautystudio",
        facebook="glowbeautystudio",
        location="Austin, TX",
        operating_region="United States",
        target_audience="Women 25-45 interested in clean beauty",
        budget="medium",
        business_goal="increase online sales and brand awareness",
        current_marketing_channels="instagram, facebook, google ads",
        pain_points="Competing with established brands, educating customers about ingredients",
        preferred_tone="warm and educational",
        brand_style="minimalist, modern, eco-conscious",
        primary_cta="Shop Now",
        competitors="The Ordinary, CeraVe, Drunk Elephant",
    )
    return bi.process(request)


@pytest.fixture
def minimal_bi_result():
    """Generate a minimal BI result with only required fields."""
    bi = BusinessIntelligenceEngine()
    request = OnboardingRequest(
        business_name="Test Salon",
        industry="salon",
    )
    return bi.process(request)


# ── MarketingKnowledge Tests ─────────────────────────────────────────────────

class TestMarketingKnowledge:
    """Tests for the Marketing Knowledge abstraction."""

    def test_singleton(self, knowledge):
        """Knowledge should be a singleton."""
        k2 = MarketingKnowledge()
        assert knowledge is k2

    def test_platform_profiles(self, knowledge):
        """Should return platform profiles for known platforms."""
        meta = knowledge.get_platform_profile("meta")
        assert meta is not None
        assert meta.name == "meta"
        assert "leads" in meta.ideal_objectives
        assert meta.min_monthly_budget_usd == 600

        google = knowledge.get_platform_profile("google")
        assert google is not None
        assert google.setup_effort == "medium"

    def test_unknown_platform(self, knowledge):
        """Should return None for unknown platforms."""
        assert knowledge.get_platform_profile("nonexistent") is None

    def test_industry_rankings(self, knowledge):
        """Should return ranked platforms for known industries."""
        rankings = knowledge.get_industry_rankings("skincare")
        assert len(rankings) == 3
        assert rankings[0]["platform"] == "instagram"
        assert rankings[1]["platform"] == "tiktok"

    def test_industry_rankings_fallback(self, knowledge):
        """Should return default rankings for unknown industries."""
        rankings = knowledge.get_industry_rankings("unknown")
        assert len(rankings) > 0

    def test_benchmarks(self, knowledge):
        """Should return benchmarks for valid platform+industry."""
        benchmarks = knowledge.get_benchmarks("google", "local_service")
        assert benchmarks is not None
        assert benchmarks.cpl_value == 70.0

    def test_benchmarks_missing(self, knowledge):
        """Should return None for invalid combinations."""
        benchmarks = knowledge.get_benchmarks("tiktok", "unknown")
        assert benchmarks is None

    def test_budget_tier(self, knowledge):
        """Should return budget tier info."""
        starter = knowledge.get_budget_tier("starter")
        assert starter["monthly_range"] == "$500 - $2,000"
        growth = knowledge.get_budget_tier("growth")
        assert growth["monthly_min"] == 2000

    def test_minimum_budgets(self, knowledge):
        """Should return minimum budget per platform."""
        google_min = knowledge.get_minimum_budget("google")
        assert google_min["monthly"] == 1000
        tiktok_min = knowledge.get_minimum_budget("tiktok")
        assert tiktok_min["daily"] == 50

    def test_strategy_frameworks(self, knowledge):
        """Should return industry-specific strategy."""
        assert "Visual-first" in knowledge.get_strategy_framework("fashion")
        assert "Local dominance" in knowledge.get_strategy_framework("local_service")
        assert "Community-driven" in knowledge.get_strategy_framework("gym")

    def test_maturity_outcomes(self, knowledge):
        """Should return maturity-based outcome projections."""
        outcomes = knowledge.get_maturity_outcomes("beginner")
        assert "month_1" in outcomes
        assert "month_3" in outcomes

    def test_phase_schedule(self, knowledge):
        """Should return maturity-adapted phase schedules."""
        beginner = knowledge.get_phase_schedule("beginner")
        assert beginner["foundation"] == (1, 3)  # Longer foundation
        established = knowledge.get_phase_schedule("established")
        assert established["foundation"] == (1, 1)  # Shorter foundation

    def test_industry_goal(self, knowledge):
        """Should return strategic goal per industry."""
        assert "booking volume" in knowledge.get_industry_goal("salon")
        assert "search" in knowledge.get_industry_goal("local_service")


# ── BlueprintValidator Tests ────────────────────────────────────────────────

class TestBlueprintValidator:
    """Tests for blueprint input validation."""

    def test_validates_full_data(self, validator, full_bi_result):
        """Full data should produce no warnings."""
        warnings = validator.validate(full_bi_result)
        errors = [w for w in warnings if w.severity == "warning"]
        assert len(errors) == 0

    def test_validates_minimal_data(self, validator, minimal_bi_result):
        """Minimal data should produce info warnings but no errors."""
        warnings = validator.validate(minimal_bi_result)
        assert len(warnings) > 0
        # With minimal data, budget_tier will be unknown
        assert any("budget_tier" in w.field for w in warnings)

    def test_validates_empty_blueprint(self, validator):
        """Empty blueprint should produce errors."""
        from ..schemas.blueprint import GrowthBlueprintOutput
        empty = GrowthBlueprintOutput(
            business_id="", blueprint_name="Test", summary="",
            phases=[], risks=[], expected_outcomes={},
            generated_at=datetime.now().isoformat(),
        )
        warnings = validator.validate_blueprint(empty)
        errors = [w for w in warnings if w.severity == "error"]
        assert any("phases" in w.field for w in errors)


# ── PlatformSelector Tests ──────────────────────────────────────────────────

class TestPlatformSelector:
    """Tests for multi-dimensional platform evaluation."""

    def test_selects_platforms_for_skincare(self, full_bi_result):
        """Skincare business should get Instagram as top recommendation."""
        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        assert len(platforms) >= 2
        assert platforms[0].platform == "instagram"
        assert platforms[0].priority == 1

    def test_selects_platforms_for_salon(self, minimal_bi_result):
        """Salon business should get Instagram+Facebook+Google."""
        selector = PlatformSelector()
        platforms = selector.select(minimal_bi_result)

        assert len(platforms) >= 2
        platform_names = [p.platform for p in platforms]
        assert "instagram" in platform_names

    def test_platforms_have_rationale(self, full_bi_result):
        """Every platform should have reasoning."""
        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        for p in platforms:
            assert len(p.rationale) > 10
            assert p.priority >= 1
            assert p.setup_effort in ("low", "medium", "high")

    def test_platforms_have_budget_share(self, full_bi_result):
        """Platforms should have budget allocation."""
        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        for p in platforms:
            assert p.budget_allocation is not None

    def test_beginner_gets_simpler_recommendations(self):
        """Beginner businesses should get lower-effort platforms prioritized."""
        bi = BusinessIntelligenceEngine()
        request = OnboardingRequest(business_name="New Salon", industry="salon")
        result = bi.process(request)

        selector = PlatformSelector()
        platforms = selector.select(result)

        # Beginner should not have expensive/hard platforms as top priority
        high_effort_early = [
            p for p in platforms[:2]
            if p.setup_effort == "high"
        ]
        assert len(high_effort_early) == 0


# ── BudgetAllocator Tests ───────────────────────────────────────────────────

class TestBudgetAllocator:
    """Tests for budget allocation logic."""

    def test_allocates_budget(self, full_bi_result, knowledge):
        """Should produce a budget allocation with platform split."""
        from ..engines.growth_blueprint.platform_selector import PlatformSelector

        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        allocator = BudgetAllocator()
        profile = full_bi_result.business_profile
        dna = full_bi_result.business_dna
        maturity = full_bi_result.business_maturity

        budget = allocator.allocate(profile, dna, maturity, platforms)

        assert budget.total_monthly_estimate is not None
        assert len(budget.platform_split) > 0
        assert len(budget.recommendation) > 10

    def test_budget_tier_respected(self, full_bi_result):
        """Budget tier should be reflected in allocation."""
        from ..engines.growth_blueprint.platform_selector import PlatformSelector

        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        allocator = BudgetAllocator()
        profile = full_bi_result.business_profile
        dna = full_bi_result.business_dna
        maturity = full_bi_result.business_maturity

        budget = allocator.allocate(profile, dna, maturity, platforms)
        # Skincare with medium budget = growth tier
        assert "growth" in budget.recommendation.lower() or "$2000" in budget.total_monthly_estimate


# ── MilestoneBuilder Tests ──────────────────────────────────────────────────

class TestMilestoneBuilder:
    """Tests for milestone generation."""

    def test_generates_milestones(self, full_bi_result):
        """Should generate milestones for all phases."""
        builder = MilestoneBuilder()
        milestones = builder.build(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
            platforms=[],
        )

        assert len(milestones) > 0
        for m in milestones:
            assert m.target_week >= 1
            assert len(m.title) > 0
            assert len(m.metric_target) > 0

    def test_milestones_have_metrics(self, full_bi_result):
        """Every milestone should have a measurable target."""
        builder = MilestoneBuilder()
        milestones = builder.build(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
            platforms=[],
        )

        for m in milestones:
            assert m.metric_target in ("CVR", "Creative count", "Impressions",
                                       "CTR", "CPA", "ROAS", "Funnel CPA",
                                       "Management time")
            assert m.metric_value is not None


# ── RiskAnalyzer Tests ──────────────────────────────────────────────────────

class TestRiskAnalyzer:
    """Tests for risk detection."""

    def test_full_data_has_few_risks(self, full_bi_result):
        """Full data should produce minimal risks."""
        analyzer = RiskAnalyzer()
        risks = analyzer.analyze(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
        )
        # Full data has website, social media, channels → fewer infrastructure risks
        infra_risks = [r for r in risks if "No website" in r.risk or "No social media" in r.risk]
        assert len(infra_risks) == 0

    def test_minimal_data_has_infrastructure_risks(self, minimal_bi_result):
        """Minimal data should produce infrastructure risks."""
        analyzer = RiskAnalyzer()
        risks = analyzer.analyze(
            profile=minimal_bi_result.business_profile,
            dna=minimal_bi_result.business_dna,
            maturity=minimal_bi_result.business_maturity,
        )
        # Minimal data lacks website and social media → risks should exist
        infra_risks = [r for r in risks if "No website" in r.risk or "No social media" in r.risk]
        assert len(infra_risks) >= 2

    def test_risks_have_mitigation(self, minimal_bi_result):
        """Every risk should have a mitigation strategy."""
        analyzer = RiskAnalyzer()
        risks = analyzer.analyze(
            profile=minimal_bi_result.business_profile,
            dna=minimal_bi_result.business_dna,
            maturity=minimal_bi_result.business_maturity,
        )

        for r in risks:
            assert len(r.likelihood) > 0
            assert len(r.impact) > 0
            assert len(r.mitigation) > 10


# ── ProjectionEngine Tests ──────────────────────────────────────────────────

class TestProjectionEngine:
    """Tests for outcome projection."""

    def test_projects_outcomes(self, full_bi_result):
        """Should return monthly projections."""
        engine = ProjectionEngine()
        outcomes = engine.project(
            dna=full_bi_result.business_dna,
            profile=full_bi_result.business_profile,
            maturity=full_bi_result.business_maturity,
        )

        assert "month_1" in outcomes
        assert "month_3" in outcomes
        assert "strategic_goal" in outcomes

    def test_beginner_different_from_established(self):
        """Beginner and established outcomes should differ."""
        bi = BusinessIntelligenceEngine()

        beginner_request = OnboardingRequest(business_name="New Co", industry="fashion")
        beginner_result = bi.process(beginner_request)

        advanced_request = OnboardingRequest(
            business_name="Established Co", industry="fashion",
            website="https://example.com", instagram="@brand",
            facebook="brand", budget="high",
            current_marketing_channels="instagram, facebook, google, tiktok",
            target_audience="Women 18-35", business_goal="scale revenue",
            products_services="Clothing",
        )
        advanced_result = bi.process(advanced_request)

        engine = ProjectionEngine()
        beginner_outcomes = engine.project(
            dna=beginner_result.business_dna,
            profile=beginner_result.business_profile,
            maturity=beginner_result.business_maturity,
        )
        advanced_outcomes = engine.project(
            dna=advanced_result.business_dna,
            profile=advanced_result.business_profile,
            maturity=advanced_result.business_maturity,
        )

        assert beginner_outcomes["month_1"] != advanced_outcomes["month_1"]


# ── ActionGenerator Tests ───────────────────────────────────────────────────

class TestActionGenerator:
    """Tests for action plan generation."""

    def test_generates_four_phases(self, full_bi_result):
        """Should generate all 4 phases."""
        from ..engines.growth_blueprint.platform_selector import PlatformSelector

        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        generator = ActionGenerator()
        phases = generator.generate_phases(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
            platforms=platforms,
        )

        assert len(phases) == 4
        assert "Foundation" in phases[0].name
        assert "Launch" in phases[1].name
        assert "Scale" in phases[2].name
        assert "Optimize" in phases[3].name

    def test_phases_have_actions(self, full_bi_result):
        """Each phase should have actions and milestones."""
        from ..engines.growth_blueprint.platform_selector import PlatformSelector

        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        generator = ActionGenerator()
        phases = generator.generate_phases(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
            platforms=platforms,
        )

        for phase in phases:
            assert len(phase.actions) > 0, f"Phase '{phase.name}' has no actions"
            assert phase.week_start >= 1
            assert phase.week_end >= phase.week_start

    def test_actions_have_priorities(self, full_bi_result):
        """Actions should have valid priorities and effort estimates."""
        from ..engines.growth_blueprint.platform_selector import PlatformSelector

        selector = PlatformSelector()
        platforms = selector.select(full_bi_result)

        generator = ActionGenerator()
        phases = generator.generate_phases(
            profile=full_bi_result.business_profile,
            dna=full_bi_result.business_dna,
            maturity=full_bi_result.business_maturity,
            platforms=platforms,
        )

        for phase in phases:
            for action in phase.actions:
                assert 1 <= action.priority <= 5
                assert action.estimated_effort in ("minutes", "hours", "days", "weeks")


# ── GrowthBlueprintEngine Integration Tests ─────────────────────────────────

class TestGrowthBlueprintEngine:
    """Integration tests for the full Growth Blueprint Engine."""

    def test_engine_initializes(self, engine):
        """Engine should initialize with all modules."""
        assert engine.validator is not None
        assert engine.platform_selector is not None
        assert engine.budget_allocator is not None
        assert engine.action_generator is not None
        assert engine.milestone_builder is not None
        assert engine.risk_analyzer is not None
        assert engine.projection_engine is not None

    def test_full_pipeline_full_data(self, engine, full_bi_result):
        """Full data should produce complete blueprint."""
        blueprint = engine.generate(full_bi_result)

        assert len(blueprint.blueprint_name) > 0
        assert len(blueprint.summary) > 0
        assert len(blueprint.strategy) > 0
        assert len(blueprint.platform_recommendations) > 0
        assert len(blueprint.phases) == 4
        assert blueprint.budget_allocation is not None

    def test_full_pipeline_minimal_data(self, engine, minimal_bi_result):
        """Minimal data should still produce valid blueprint."""
        blueprint = engine.generate(minimal_bi_result)

        assert len(blueprint.blueprint_name) > 0
        assert len(blueprint.platform_recommendations) > 0
        assert len(blueprint.phases) == 4

    def test_platforms_ranked_by_industry(self, engine):
        """Different industries should get different platform rankings."""
        bi = BusinessIntelligenceEngine()

        skincare_req = OnboardingRequest(business_name="Skin Co", industry="skincare")
        clinic_req = OnboardingRequest(business_name="Clinic Co", industry="clinic")

        skincare_bp = engine.generate(bi.process(skincare_req))
        clinic_bp = engine.generate(bi.process(clinic_req))

        skincare_platforms = [p.platform for p in skincare_bp.platform_recommendations]
        clinic_platforms = [p.platform for p in clinic_bp.platform_recommendations]

        # Skincare should favor visual platforms; clinic should favor search
        assert "instagram" in skincare_platforms[:2]
        assert "google" in clinic_platforms[:2]

    def test_confidence_reflected(self, engine):
        """Low BI confidence should propagate to warnings."""
        bi = BusinessIntelligenceEngine()
        request = OnboardingRequest(business_name="Minimal Co", industry="fashion")
        result = bi.process(request)

        blueprint = engine.generate(result)
        # Low data → low confidence → risks about missing data
        infra_risks = [r for r in blueprint.risks
                       if "website" in r.risk.lower() or "social media" in r.risk.lower()]
        assert len(infra_risks) > 0

    def test_all_industries_supported(self, engine):
        """Engine should work across all 8 supported industries."""
        bi = BusinessIntelligenceEngine()

        for industry in ["fashion", "jewelry", "skincare", "beauty",
                         "salon", "clinic", "gym", "local_service"]:
            request = OnboardingRequest(
                business_name=f"Test {industry.title()}",
                industry=industry,
            )
            result = bi.process(request)
            blueprint = engine.generate(result)

            assert len(blueprint.platform_recommendations) > 0, f"{industry}: no platforms"
            assert len(blueprint.phases) == 4, f"{industry}: not 4 phases"
            assert blueprint.budget_allocation is not None, f"{industry}: no budget"
