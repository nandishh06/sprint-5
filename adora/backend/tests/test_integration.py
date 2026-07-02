"""
End-to-end integration tests for the complete onboarding pipeline.

Tests the full customer journey: API → Service → Engines → Persistence → Response.
"""

import pytest
from httpx import AsyncClient, ASGITransport

from ..app.main import app
from ..schemas.onboarding import OnboardingRequest
from ..schemas.responses import FullOnboardingResponse
from ..services.blueprint import BlueprintService
from ..repositories.business import BusinessRepository
from ..repositories.blueprint import BlueprintRepository
from ..engines.business_intelligence import BusinessIntelligenceEngine
from ..engines.growth_blueprint import GrowthBlueprintEngine


# ── Service-Level Integration Tests ─────────────────────────────────────────

class TestBlueprintService:
    """Tests for the BlueprintService orchestrator with UnitOfWork."""

    @pytest.fixture
    def service(self):
        return BlueprintService(
            bi_engine=BusinessIntelligenceEngine(),
            blueprint_engine=GrowthBlueprintEngine(),
        )

    @pytest.mark.asyncio
    async def test_transaction_rollback_on_failure(self):
        """If blueprint generation fails, nothing should be persisted."""
        from ..core.unit_of_work import UnitOfWork

        bi = BusinessIntelligenceEngine()
        request = OnboardingRequest(
            business_name="Rollback Test",
            industry="fashion",
        )
        bi_result = bi.process(request)

        business_id = None
        class SimulatedPipelineError(Exception):
            pass

        try:
            async with UnitOfWork() as uow:
                business_data = await uow.businesses.create_business(
                    organization_id="default",
                    name=bi_result.business_profile.business_name,
                    industry=bi_result.business_profile.industry,
                    maturity=bi_result.business_maturity.level,
                )
                business_id = business_data["id"]

                # Raise inside the UoW — context manager sees the exception
                raise SimulatedPipelineError("Pipeline failed mid-way")
        except SimulatedPipelineError:
            pass  # Expected — UoW rolled back

        # Verify nothing was persisted
        assert business_id is not None, "Business should have been created in-memory"
        from ..repositories.business import BusinessRepository
        repo = BusinessRepository()
        retrieved = await repo.get_business(business_id)
        assert retrieved is None, f"Business {business_id} should not exist after rollback"

    @pytest.mark.asyncio
    async def test_unit_of_work_commits_atomically(self, service, full_request):
        """All entities should be persisted when UoW commits."""
        response = await service.process_onboarding(full_request)
        business_id = response.business_id

        # Verify everything persisted
        from ..repositories.business import BusinessRepository
        from ..repositories.blueprint import BlueprintRepository

        biz_repo = BusinessRepository()
        bp_repo = BlueprintRepository()

        business = await biz_repo.get_business(business_id)
        assert business is not None, "Business should exist"

        profile = await biz_repo.get_business_profile(business_id)
        assert profile is not None, "Profile should exist"

        dna = await biz_repo.get_business_dna(business_id)
        assert dna is not None, "DNA should exist"

        blueprint = await bp_repo.get_active_blueprint(business_id)
        assert blueprint is not None, "Blueprint should exist"

    @pytest.fixture
    def full_request(self):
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
            pain_points="Competing with established brands",
            preferred_tone="warm and educational",
            brand_style="minimalist, modern, eco-conscious",
            primary_cta="Shop Now",
            competitors="The Ordinary, CeraVe, Drunk Elephant",
        )

    @pytest.fixture
    def minimal_request(self):
        return OnboardingRequest(
            business_name="Test Salon",
            industry="salon",
        )

    @pytest.mark.asyncio
    async def test_full_pipeline_returns_complete_response(self, service, full_request):
        """Full data should produce complete response with all sections."""
        response = await service.process_onboarding(full_request)

        assert isinstance(response, FullOnboardingResponse)
        assert len(response.business_id) > 0
        assert response.confidence_score > 0.5

        # Business Intelligence fields
        assert response.business_dna.business_identity is not None
        assert response.business_maturity.level is not None
        assert response.customer_persona.age_group is not None
        assert response.business_profile.business_name == "Glow Beauty Studio"

        # Growth Blueprint fields
        assert response.growth_blueprint is not None
        assert len(response.growth_blueprint.blueprint_name) > 0
        assert len(response.growth_blueprint.summary) > 0
        assert len(response.growth_blueprint.strategy) > 0
        assert len(response.growth_blueprint.phases) == 4

    @pytest.mark.asyncio
    async def test_minimal_data_still_produces_blueprint(self, service, minimal_request):
        """Minimal data should still produce a valid blueprint."""
        response = await service.process_onboarding(minimal_request)

        assert isinstance(response, FullOnboardingResponse)
        assert len(response.business_id) > 0
        assert response.growth_blueprint is not None
        assert len(response.growth_blueprint.platform_recommendations) > 0
        assert len(response.growth_blueprint.phases) == 4

    @pytest.mark.asyncio
    async def test_business_is_persisted(self, service, full_request):
        """Business should be persisted and retrievable."""
        response = await service.process_onboarding(full_request)
        business = await service.get_business(response.business_id)
        assert business is not None
        assert business["name"] == "Glow Beauty Studio"

    @pytest.mark.asyncio
    async def test_blueprint_is_persisted(self, service, full_request):
        """Blueprint should be persisted and retrievable."""
        response = await service.process_onboarding(full_request)
        blueprint = await service.get_business_blueprint(response.business_id)
        assert blueprint is not None
        assert "Growth Blueprint" in blueprint["name"]

    @pytest.mark.asyncio
    async def test_maturity_reflects_data_quality(self, service):
        """More complete data should produce higher maturity."""
        minimal = OnboardingRequest(business_name="Test Co", industry="fashion")
        full = OnboardingRequest(
            business_name="Full Co", industry="fashion",
            website="https://example.com", instagram="@brand",
            facebook="brand", budget="high",
            current_marketing_channels="instagram, facebook, google",
            target_audience="Women 18-35",
            business_goal="scale revenue",
            products_services="Clothing and accessories",
        )

        minimal_resp = await service.process_onboarding(minimal)
        full_resp = await service.process_onboarding(full)

        # Minimal data → beginner; full data → higher maturity
        maturity_levels = {"beginner": 0, "growing": 1, "scaling": 2, "established": 3}
        assert maturity_levels[full_resp.business_maturity.level] >= maturity_levels[minimal_resp.business_maturity.level]

    @pytest.mark.asyncio
    async def test_platforms_are_industry_specific(self, service):
        """Different industries should get different platform rankings."""
        salon = OnboardingRequest(business_name="Salon A", industry="salon")
        clinic = OnboardingRequest(business_name="Clinic B", industry="clinic")

        salon_resp = await service.process_onboarding(salon)
        clinic_resp = await service.process_onboarding(clinic)

        salon_platforms = [p.platform for p in salon_resp.growth_blueprint.platform_recommendations]
        clinic_platforms = [p.platform for p in clinic_resp.growth_blueprint.platform_recommendations]

        # Salon should have instagram high; clinic should have google high
        assert "instagram" in salon_platforms[:2]
        assert "google" in clinic_platforms[:2]


# ── API-Level Integration Tests ─────────────────────────────────────────────

class TestOnboardingAPI:
    """Tests for HTTP API endpoints."""

    @pytest.fixture
    def client(self):
        transport = ASGITransport(app=app)
        return AsyncClient(transport=transport, base_url="http://test")

    @pytest.mark.asyncio
    async def test_health_endpoint(self, client):
        """GET /api/v1/health should return healthy."""
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_onboarding_full_data(self, client):
        """POST /api/v1/onboarding with full data should return 201."""
        payload = {
            "business_name": "Glow Beauty Studio",
            "industry": "skincare",
            "products_services": "Organic face serums",
            "business_description": "Premium skincare brand",
            "website": "https://glowbeautystudio.com",
            "instagram": "@glowbeautystudio",
            "facebook": "glowbeautystudio",
            "location": "Austin, TX",
            "target_audience": "Women 25-45",
            "budget": "medium",
            "business_goal": "increase online sales",
            "current_marketing_channels": "instagram, facebook",
        }
        response = await client.post("/api/v1/onboarding", json=payload)
        assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"

        data = response.json()
        # Business fields
        assert len(data["business_id"]) > 0
        assert data["business_dna"]["business_identity"] is not None
        assert data["business_maturity"]["level"] is not None
        assert data["customer_persona"]["age_group"] is not None
        assert data["business_profile"]["business_name"] == "Glow Beauty Studio"
        assert data["confidence_score"] > 0.0
        assert data["processed_at"] is not None

        # Blueprint fields
        assert "growth_blueprint" in data
        assert len(data["growth_blueprint"]["blueprint_name"]) > 0
        assert len(data["growth_blueprint"]["summary"]) > 0
        assert len(data["growth_blueprint"]["strategy"]) > 0
        assert len(data["growth_blueprint"]["platform_recommendations"]) > 0
        assert data["growth_blueprint"]["budget_allocation"] is not None
        assert len(data["growth_blueprint"]["phases"]) == 4
        assert len(data["growth_blueprint"]["risks"]) >= 0
        assert len(data["growth_blueprint"]["expected_outcomes"]) > 0

    @pytest.mark.asyncio
    async def test_onboarding_minimal_data(self, client):
        """POST /api/v1/onboarding with minimal data should return 201."""
        payload = {
            "business_name": "Test Salon",
            "industry": "salon",
        }
        response = await client.post("/api/v1/onboarding", json=payload)
        assert response.status_code == 201, f"Expected 201, got {response.status_code}"

        data = response.json()
        assert "growth_blueprint" in data
        assert len(data["growth_blueprint"]["platform_recommendations"]) > 0
        assert len(data["growth_blueprint"]["phases"]) == 4

    @pytest.mark.asyncio
    async def test_onboarding_invalid_industry(self, client):
        """POST /api/v1/onboarding with invalid industry should return 422."""
        payload = {
            "business_name": "Bad Co",
            "industry": "enterprise_software",
        }
        response = await client.post("/api/v1/onboarding", json=payload)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_onboarding_missing_name(self, client):
        """POST /api/v1/onboarding without business_name should return 422."""
        payload = {"industry": "fashion"}
        response = await client.post("/api/v1/onboarding", json=payload)
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_business_after_onboarding(self, client):
        """GET /api/v1/businesses/{id} should work after onboarding."""
        # First create a business
        create_resp = await client.post("/api/v1/onboarding", json={
            "business_name": "Get Test",
            "industry": "fashion",
        })
        assert create_resp.status_code == 201
        business_id = create_resp.json()["business_id"]

        # Then retrieve it
        get_resp = await client.get(f"/api/v1/businesses/{business_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["name"] == "Get Test"

    @pytest.mark.asyncio
    async def test_get_nonexistent_business(self, client):
        """GET /api/v1/businesses/nonexistent should return 404."""
        response = await client.get("/api/v1/businesses/nonexistent-id")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_blueprint_after_onboarding(self, client):
        """GET /api/v1/businesses/{id}/blueprint should return blueprint."""
        create_resp = await client.post("/api/v1/onboarding", json={
            "business_name": "Blueprint Test",
            "industry": "skincare",
            "budget": "medium",
            "products_services": "Serums",
        })
        assert create_resp.status_code == 201
        business_id = create_resp.json()["business_id"]

        bp_resp = await client.get(f"/api/v1/businesses/{business_id}/blueprint")
        assert bp_resp.status_code == 200
        data = bp_resp.json()
        assert "Growth Blueprint" in data["name"]
        assert "strategy" in data

    @pytest.mark.asyncio
    async def test_get_nonexistent_blueprint(self, client):
        """GET /api/v1/businesses/nonexistent/blueprint should return 404."""
        response = await client.get("/api/v1/businesses/nonexistent/blueprint")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_full_response_all_sections(self, client):
        """Full response should have all required sections for the frontend."""
        payload = {
            "business_name": "Complete Test",
            "industry": "fashion",
            "products_services": "Clothing",
            "target_audience": "Women 18-35",
            "budget": "medium",
            "business_goal": "increase sales",
        }
        response = await client.post("/api/v1/onboarding", json=payload)
        assert response.status_code == 201
        data = response.json()

        # All required dashboard sections
        required_sections = [
            "business_id",
            "business_dna",
            "business_maturity",
            "customer_persona",
            "business_profile",
            "confidence_score",
            "processed_at",
            "growth_blueprint",
        ]
        for section in required_sections:
            assert section in data, f"Missing required section: {section}"

        # Blueprint sub-sections required by dashboard
        bp = data["growth_blueprint"]
        required_bp_sections = [
            "blueprint_name",
            "summary",
            "strategy",
            "platform_recommendations",
            "budget_allocation",
            "phases",
            "risks",
            "expected_outcomes",
        ]
        for section in required_bp_sections:
            assert section in bp, f"Missing required blueprint section: {section}"
