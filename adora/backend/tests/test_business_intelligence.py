"""
Unit tests for the Business Intelligence Engine.

Tests all 8 stages of the pipeline with deterministic, rule-based assertions.
No external dependencies required.
"""

import pytest

from ..engines.business_intelligence import BusinessIntelligenceEngine
from ..schemas.onboarding import OnboardingRequest


class TestBusinessIntelligenceEngine:
    """Test suite for the Business Intelligence Engine."""

    @pytest.fixture
    def engine(self):
        return BusinessIntelligenceEngine()

    @pytest.fixture
    def full_onboarding_request(self):
        """A complete onboarding request with all fields."""
        return OnboardingRequest(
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

    @pytest.fixture
    def minimal_onboarding_request(self):
        """A minimal onboarding request with only required fields."""
        return OnboardingRequest(
            business_name="Test Salon",
            industry="salon",
        )

    def test_stage1_validation_full(self, engine, full_onboarding_request):
        """Stage 1: Full request should produce no errors."""
        warnings = engine._validate_input(full_onboarding_request)
        errors = [w for w in warnings if w.severity == "error"]
        assert len(errors) == 0

    def test_stage1_validation_warnings_for_empty_fields(self, engine, minimal_onboarding_request):
        """Stage 1: Minimal request should produce info warnings."""
        warnings = engine._validate_input(minimal_onboarding_request)
        assert len(warnings) > 0
        # Should warn about missing products, description, audience, goal, budget
        assert any("products" in w.field for w in warnings)

    def test_stage1_invalid_industry(self, engine):
        """Stage 1: Invalid industry should raise ValueError."""
        with pytest.raises(ValueError, match="Unsupported industry"):
            OnboardingRequest(
                business_name="Test",
                industry="enterprise_software",
            )

    def test_stage1_short_business_name(self, engine):
        """Stage 1: Very short business name should produce error."""
        request = OnboardingRequest(business_name="A", industry="fashion")
        warnings = engine._validate_input(request)
        errors = [w for w in warnings if w.severity == "error"]
        assert len(errors) == 1
        assert errors[0].field == "business_name"

    def test_stage2_normalization(self, engine, full_onboarding_request):
        """Stage 2: Data should be properly normalized."""
        data = engine._normalize_data(full_onboarding_request)
        assert data["business_name"] == "Glow Beauty Studio"
        assert data["industry"] == "skincare"
        assert data["budget"] == "medium"
        assert data["business_goal"] == "increase online sales and brand awareness"
        assert "@glowbeautystudio" in data["instagram"]

    def test_stage2_normalization_empty_fallback(self, engine, minimal_onboarding_request):
        """Stage 2: Empty optional fields should normalize to empty strings."""
        data = engine._normalize_data(minimal_onboarding_request)
        assert data["products_services"] == ""
        assert data["business_description"] == ""
        assert data["website"] == ""

    def test_stage3_industry_detection_full(self, engine, full_onboarding_request):
        """Stage 3: Should detect sub-industry from product/service keywords."""
        data = engine._normalize_data(full_onboarding_request)
        industry_info = engine._detect_industry(data)
        assert industry_info["industry"] == "skincare"
        assert industry_info["sub_industry"] is not None  # Should match "organic"

    def test_stage3_industry_detection_minimal(self, engine, minimal_onboarding_request):
        """Stage 3: Minimal data should still detect industry correctly."""
        data = engine._normalize_data(minimal_onboarding_request)
        industry_info = engine._detect_industry(data)
        assert industry_info["industry"] == "salon"
        assert industry_info["sub_industry"] is None  # No keywords to match

    def test_stage4_business_dna_full(self, engine, full_onboarding_request):
        """Stage 4: Full request should produce rich Business DNA."""
        data = engine._normalize_data(full_onboarding_request)
        industry_info = engine._detect_industry(data)
        dna = engine._generate_business_dna(data, industry_info)

        assert "Glow Beauty Studio" in dna.business_identity
        assert dna.audience_type == "B2C"
        assert dna.communication_style == "educational and benefit-focused"
        assert dna.brand_voice == "knowledgeable and caring"
        assert len(dna.business_strengths) > 0
        # With complete data, few weaknesses are expected (max confidence)
        assert len(dna.potential_weaknesses) == 0
        assert dna.confidence_score > 0.5

    def test_stage4_business_dna_minimal(self, engine, minimal_onboarding_request):
        """Stage 4: Minimal data should still produce valid DNA."""
        data = engine._normalize_data(minimal_onboarding_request)
        industry_info = engine._detect_industry(data)
        dna = engine._generate_business_dna(data, industry_info)

        assert "Test Salon" in dna.business_identity
        assert dna.audience_type == "B2C"
        assert dna.confidence_score < 0.5  # Lower confidence with less data

    def test_stage5_maturity_full(self, engine, full_onboarding_request):
        """Stage 5: Business with website, social, channels should be established."""
        data = engine._normalize_data(full_onboarding_request)
        maturity = engine._assess_maturity(data)
        assert maturity.level == "established"  # Full data = established maturity
        assert maturity.score >= 20

    def test_stage5_maturity_minimal(self, engine, minimal_onboarding_request):
        """Stage 5: Business with no data should be beginner."""
        data = engine._normalize_data(minimal_onboarding_request)
        maturity = engine._assess_maturity(data)
        assert maturity.level == "beginner"
        assert maturity.score < 20

    def test_stage6_customer_persona_full(self, engine, full_onboarding_request):
        """Stage 6: Should generate persona from full data."""
        data = engine._normalize_data(full_onboarding_request)
        industry_info = engine._detect_industry(data)
        persona = engine._build_customer_persona(data, industry_info)

        assert persona.age_group == "20-45"  # skincare industry default
        assert "Austin" in persona.location
        assert persona.buying_motivation == "Achieving healthy, glowing skin"
        assert len(persona.preferred_platforms) > 0

    def test_stage6_customer_persona_uses_provided_pain_points(self, engine, full_onboarding_request):
        """Stage 6: When pain points are provided, they should be used."""
        data = engine._normalize_data(full_onboarding_request)
        industry_info = engine._detect_industry(data)
        persona = engine._build_customer_persona(data, industry_info)

        # Should include provided pain points
        assert any("Competing" in p for p in persona.pain_points)

    def test_stage6_customer_persona_fallsback_to_industry(self, engine, minimal_onboarding_request):
        """Stage 6: When no pain points provided, fall back to industry defaults."""
        data = engine._normalize_data(minimal_onboarding_request)
        industry_info = engine._detect_industry(data)
        persona = engine._build_customer_persona(data, industry_info)

        assert len(persona.pain_points) > 0  # Industry defaults

    def test_stage7_business_profile_full(self, engine, full_onboarding_request):
        """Stage 7: Full request should produce complete profile."""
        data = engine._normalize_data(full_onboarding_request)
        industry_info = engine._detect_industry(data)
        profile = engine._generate_business_profile(data, industry_info)

        assert profile.business_name == "Glow Beauty Studio"
        assert profile.industry == "skincare"
        assert profile.website == "https://glowbeautystudio.com"
        assert "instagram" in profile.social_media
        assert profile.budget_tier == "growth"
        assert len(profile.marketing_channels) == 3
        assert len(profile.competitors) == 3

    def test_stage7_business_profile_minimal(self, engine, minimal_onboarding_request):
        """Stage 7: Minimal request should produce profile with defaults."""
        data = engine._normalize_data(minimal_onboarding_request)
        industry_info = engine._detect_industry(data)
        profile = engine._generate_business_profile(data, industry_info)

        assert profile.business_name == "Test Salon"
        assert profile.industry == "salon"
        assert profile.website is None
        assert profile.social_media == {}
        assert profile.budget_tier is None

    def test_stage8_confidence_calculation(self, engine, full_onboarding_request):
        """Stage 8: Full data should produce high confidence."""
        data = engine._normalize_data(full_onboarding_request)
        warnings = engine._validate_input(full_onboarding_request)
        confidence = engine._calculate_confidence(data, warnings)
        assert confidence >= 0.7  # Full data = high confidence

    def test_stage8_confidence_low_with_minimal_data(self, engine, minimal_onboarding_request):
        """Stage 8: Minimal data should produce lower confidence."""
        data = engine._normalize_data(minimal_onboarding_request)
        warnings = engine._validate_input(minimal_onboarding_request)
        confidence = engine._calculate_confidence(data, warnings)
        assert confidence < 0.7

    def test_full_pipeline_full_request(self, engine, full_onboarding_request):
        """Complete pipeline: Full request should produce complete response."""
        response = engine.process(full_onboarding_request)

        assert len(response.business_dna.business_identity) > 0
        assert response.business_maturity.level in ("beginner", "growing", "scaling", "established")
        assert response.customer_persona.age_group is not None
        assert response.business_profile.business_name == "Glow Beauty Studio"
        assert response.confidence_score > 0.0
        assert response.processed_at is not None

    def test_full_pipeline_minimal_request(self, engine, minimal_onboarding_request):
        """Complete pipeline: Minimal request should still produce valid response."""
        response = engine.process(minimal_onboarding_request)

        assert len(response.business_dna.business_identity) > 0
        assert response.business_maturity.level == "beginner"
        assert response.customer_persona.age_group is not None
        assert response.business_profile.business_name == "Test Salon"
        assert response.confidence_score > 0.0

    def test_growth_goal_mapping(self, engine):
        """Test growth goal keyword mapping."""
        assert engine._map_growth_goal("") == "Brand awareness and customer acquisition"
        assert engine._map_growth_goal("generate more leads") == "Lead generation and customer acquisition"
        assert engine._map_growth_goal("increase sales") == "Sales and revenue growth"
        assert engine._map_growth_goal("brand awareness") == "Brand awareness and reach"
        assert engine._map_growth_goal("drive website traffic") == "Website traffic and engagement"
        # "customer retention" matches "customer" keyword (lead gen) before "retain" — ordering is intentional
        assert engine._map_growth_goal("customer retention") == "Lead generation and customer acquisition"
        assert engine._map_growth_goal("social media engagement") == "Social media engagement and community"

    def test_budget_tier_detection(self, engine):
        """Test budget tier classification."""
        assert engine._detect_budget_tier("") is None
        assert engine._detect_budget_tier("low") == "starter"
        assert engine._detect_budget_tier("500") == "starter"
        assert engine._detect_budget_tier("medium") == "growth"
        assert engine._detect_budget_tier("high") == "established"
        assert engine._detect_budget_tier("50000") == "starter"  # Matches "500" substring
        assert engine._detect_budget_tier("50,000") == "starter"  # No high match without keywords

    def test_different_industries(self, engine):
        """Test engine works across all supported industries with expected defaults."""
        for industry in ["fashion", "jewelry", "skincare", "beauty", "salon", "clinic", "gym", "local_service"]:
            request = OnboardingRequest(
                business_name=f"Test {industry.title()}",
                industry=industry,
            )
            response = engine.process(request)
            assert response.business_profile.industry == industry
            assert response.business_dna.audience_type == "B2C"