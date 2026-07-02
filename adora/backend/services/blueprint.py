"""
Blueprint Service — Orchestrates the complete onboarding-to-blueprint pipeline.

Uses UnitOfWork for atomic transactions across all persistence operations.
Services orchestrate. Engines reason. Repositories persist.
"""

from typing import Optional

from ..core.unit_of_work import UnitOfWork
from ..engines.business_intelligence import BusinessIntelligenceEngine
from ..engines.growth_blueprint import GrowthBlueprintEngine
from ..repositories.business import BusinessRepository
from ..repositories.blueprint import BlueprintRepository
from ..schemas.onboarding import OnboardingRequest
from ..schemas.responses import BlueprintSummary, FullOnboardingResponse


class BlueprintService:
    """
    Orchestrates the complete intelligence pipeline inside a single UnitOfWork.

    Flow:
        1. Run BI Engine (no DB)
        2. Open UnitOfWork → shared session
        3. Persist Business, Profile, DNA (atomic)
        4. Run Blueprint Engine (no DB)
        5. Persist Blueprint, Actions, Milestones (same session)
        6. Commit — all or nothing
        7. Return response
    """

    def __init__(
        self,
        bi_engine: Optional[BusinessIntelligenceEngine] = None,
        blueprint_engine: Optional[GrowthBlueprintEngine] = None,
    ):
        self.bi_engine = bi_engine or BusinessIntelligenceEngine()
        self.blueprint_engine = blueprint_engine or GrowthBlueprintEngine()

    async def process_onboarding(
        self,
        request: OnboardingRequest,
        organization_id: str = "default",
    ) -> FullOnboardingResponse:
        """
        Process the full onboarding pipeline inside an atomic UnitOfWork.

        If any persistence step fails, ALL changes roll back.
        """
        # ── Step 1: Run Business Intelligence Engine (no DB) ────
        bi_result = self.bi_engine.process(request)

        # ── Steps 2-7: Inside an atomic UnitOfWork ──────────────
        async with UnitOfWork() as uow:
            business_repo = uow.businesses
            blueprint_repo = uow.blueprints

            # Step 2: Persist Business entity
            business_data = await business_repo.create_business(
                organization_id=organization_id,
                name=bi_result.business_profile.business_name,
                industry=bi_result.business_profile.industry,
                sub_industry=bi_result.business_profile.sub_industry,
                description=bi_result.business_profile.description,
                website_url=bi_result.business_profile.website,
                maturity=bi_result.business_maturity.level,
            )
            business_id = business_data["id"]

            # Step 3: Persist Business Profile
            await business_repo.create_business_profile(
                business_id=business_id,
                social_media_links=bi_result.business_profile.social_media,
                onboarding_completed=True,
                onboarding_step="completed",
            )

            # Step 4: Persist Business DNA
            voice_profile = {
                "business_identity": bi_result.business_dna.business_identity,
                "brand_positioning": bi_result.business_dna.brand_positioning,
                "target_market": bi_result.business_dna.target_market,
                "core_offer": bi_result.business_dna.core_offer,
                "audience_type": bi_result.business_dna.audience_type,
                "audience_intent": bi_result.business_dna.audience_intent,
                "business_category": bi_result.business_dna.business_category,
                "marketing_maturity": bi_result.business_dna.marketing_maturity,
                "communication_style": bi_result.business_dna.communication_style,
                "brand_voice": bi_result.business_dna.brand_voice,
                "strengths": bi_result.business_dna.business_strengths,
                "weaknesses": bi_result.business_dna.potential_weaknesses,
                "complexity": bi_result.business_dna.estimated_complexity,
                "growth_goal": bi_result.business_dna.growth_goal,
            }
            await business_repo.create_business_dna(
                business_id=business_id,
                voice_profile=voice_profile,
                full_dna=bi_result.business_dna.model_dump(),
                extraction_confidence=self._confidence_to_label(bi_result.confidence_score),
            )

            # Set business_id on BI result for downstream use
            bi_result.business_id = business_id

            # Step 5: Run Growth Blueprint Engine (no DB)
            blueprint_result = self.blueprint_engine.generate(bi_result)
            blueprint_result.business_id = business_id

            # Step 6: Persist Blueprint
            bp_data = await blueprint_repo.create_blueprint(
                business_id=business_id,
                name=blueprint_result.blueprint_name,
                summary=blueprint_result.summary,
                strategy=blueprint_result.strategy,
                platform_recommendations={
                    "recommendations": [p.model_dump() for p in blueprint_result.platform_recommendations]
                },
                budget_recommendation=(
                    blueprint_result.budget_allocation.model_dump()
                    if blueprint_result.budget_allocation else None
                ),
                risks=[r.model_dump() for r in blueprint_result.risks],
                expected_outcomes=blueprint_result.expected_outcomes,
            )

            # Step 7: Persist Actions & Milestones
            all_actions = []
            all_milestones = []
            for phase in blueprint_result.phases:
                for action in phase.actions:
                    all_actions.append(action.model_dump())
                for milestone in phase.milestones:
                    all_milestones.append(milestone.model_dump())

            if all_actions:
                await blueprint_repo.create_blueprint_actions(bp_data["id"], all_actions)
            if all_milestones:
                await blueprint_repo.create_blueprint_milestones(bp_data["id"], all_milestones)

            # Commit — all or nothing
            await uow.commit()

        # ── Step 8: Build response ──────────────────────────────
        return FullOnboardingResponse(
            business_id=business_id,
            business_dna=bi_result.business_dna,
            business_maturity=bi_result.business_maturity,
            customer_persona=bi_result.customer_persona,
            business_profile=bi_result.business_profile,
            validation_warnings=bi_result.validation_warnings,
            confidence_score=bi_result.confidence_score,
            processed_at=bi_result.processed_at,
            growth_blueprint=BlueprintSummary.from_blueprint_output(blueprint_result),
        )

    async def get_business_blueprint(
        self, business_id: str
    ) -> Optional[dict]:
        """Retrieve the persisted blueprint for a business (standalone read)."""
        repo = BlueprintRepository()
        return await repo.get_active_blueprint(business_id)

    async def get_business(self, business_id: str) -> Optional[dict]:
        """Retrieve a business by ID (standalone read)."""
        repo = BusinessRepository()
        return await repo.get_business(business_id)

    @staticmethod
    def _confidence_to_label(score: float) -> str:
        if score >= 0.8:
            return "high"
        elif score >= 0.5:
            return "medium"
        return "low"
