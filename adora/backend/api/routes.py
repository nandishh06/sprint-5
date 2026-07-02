"""
API Routes — Onboarding + Platform Integration + Campaign Intelligence.

POST   /api/v1/onboarding                     — Full onboarding pipeline
GET    /api/v1/businesses/{id}                — Get business
GET    /api/v1/businesses/{id}/blueprint      — Get active blueprint
GET    /api/v1/health                         — Health check

Platform Integration:
GET    /api/v1/platforms/meta/auth             — Get Meta OAuth URL
GET    /api/v1/platforms/meta/callback         — Meta OAuth callback
GET    /api/v1/platforms/google/auth           — Get Google OAuth URL
GET    /api/v1/platforms/google/callback       — Google OAuth callback
POST   /api/v1/platforms/{business_id}/sync   — Trigger campaign sync
GET    /api/v1/businesses/{id}/connections    — List platform connections
POST   /api/v1/connections/{id}/disconnect    — Revoke a connection

Campaign Intelligence:
GET    /api/v1/businesses/{id}/campaigns      — List synced campaigns
GET    /api/v1/businesses/{id}/analysis       — Run campaign intelligence
GET    /api/v1/businesses/{id}/recommendations — Get persisted recommendations
"""

import os
from typing import Any, Dict

from fastapi import APIRouter, HTTPException, Query, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from ..engines.campaign_intelligence import CampaignIntelligenceEngine
from ..platforms import MetaConnector, GoogleConnector
from ..platforms.sync_service import CampaignSyncService
from ..platforms.token_store import TokenStore
from ..schemas.onboarding import OnboardingRequest
from ..schemas.responses import FullOnboardingResponse
from ..schemas.types import CampaignHealthAnalysis
from ..services.blueprint import BlueprintService

router = APIRouter(prefix="/api/v1")
service = BlueprintService()
limiter = Limiter(key_func=get_remote_address)

# Platform connectors instantiated on every request (no state)
# Config loaded from env vars at import time


# ── Onboarding (existing) ─────────────────────────────────────────────

@router.post(
    "/onboarding",
    response_model=FullOnboardingResponse,
    status_code=201,
)
@limiter.limit("10/minute")
async def submit_onboarding(
    request: Request,
    body: OnboardingRequest,
) -> FullOnboardingResponse:
    try:
        return await service.process_onboarding(body)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Onboarding failed: {str(e)}")


@router.get("/businesses/{business_id}")
async def get_business(business_id: str) -> Dict[str, Any]:
    business = await service.get_business(business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business


@router.get("/businesses/{business_id}/blueprint")
async def get_business_blueprint(business_id: str) -> Dict[str, Any]:
    blueprint = await service.get_business_blueprint(business_id)
    if not blueprint:
        raise HTTPException(status_code=404, detail="No blueprint found")
    return blueprint


@router.get("/health")
async def health_check() -> Dict[str, str]:
    return {"status": "healthy", "version": "0.1.0"}


# ── Platform Auth ─────────────────────────────────────────────────────

@router.get("/platforms/meta/auth")
async def meta_auth_url(
    business_id: str = Query(..., description="Business ID for the connection"),
    state: str = Query("", description="OAuth state parameter"),
):
    """Get the Meta authorization URL. User visits this to connect their ad account."""
    meta = MetaConnector()
    url = meta.get_authorization_url(state=state or business_id)
    return {"authorization_url": url}


@router.get("/platforms/meta/callback")
async def meta_callback(
    code: str = Query(...),
    state: str = Query(""),
):
    """Meta OAuth callback — exchange code for tokens."""
    meta = MetaConnector()
    try:
        result = await meta.exchange_code(business_id=state, authorization_code=code)
        return {
            "status": "connected",
            "connection_id": result["connection_id"],
            "ad_accounts": result.get("ad_accounts", []),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Meta OAuth failed: {str(e)}")


@router.get("/platforms/google/auth")
async def google_auth_url(
    business_id: str = Query(..., description="Business ID for the connection"),
    state: str = Query("", description="OAuth state parameter"),
):
    """Get the Google authorization URL."""
    google = GoogleConnector()
    url = google.get_authorization_url(state=state or business_id)
    return {"authorization_url": url}


@router.get("/platforms/google/callback")
async def google_callback(
    code: str = Query(...),
    state: str = Query(""),
):
    """Google OAuth callback — exchange code for tokens."""
    google = GoogleConnector()
    try:
        result = await google.exchange_code(business_id=state, authorization_code=code)
        return {
            "status": "connected",
            "connection_id": result["connection_id"],
            "customer_ids": result.get("customer_ids", []),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Google OAuth failed: {str(e)}")


# ── Connection Management ─────────────────────────────────────────────

@router.get("/businesses/{business_id}/connections")
async def list_connections(business_id: str):
    """List all platform connections for a business."""
    store = TokenStore()
    connections = await store.get_business_connections(business_id)
    return {"business_id": business_id, "connections": connections}


@router.post("/connections/{connection_id}/disconnect")
async def disconnect_platform(connection_id: str):
    """Revoke a platform connection."""
    store = TokenStore()
    success = await store.disconnect(connection_id)
    if not success:
        raise HTTPException(status_code=404, detail="Connection not found")
    return {"status": "disconnected", "connection_id": connection_id}


# ── Campaign Sync ─────────────────────────────────────────────────────

@router.post("/platforms/{business_id}/sync")
async def trigger_sync(business_id: str):
    """Trigger a campaign sync from all connected platforms."""
    sync_service = CampaignSyncService()
    try:
        result = await sync_service.sync_business_campaigns(business_id)
        return {"status": "completed", "business_id": business_id, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")


@router.get("/businesses/{business_id}/campaigns")
async def list_campaigns(business_id: str):
    """List all synced campaigns for a business."""
    from sqlalchemy import select as _select
    from ..core.database import AsyncSessionLocal as _Session
    from ..models.campaign import Campaign as _Campaign
    import uuid

    try:
        b_id = uuid.UUID(business_id)
    except (ValueError, AttributeError):
        raise HTTPException(status_code=400, detail="Invalid business_id")

    async with _Session() as session:
        result = await session.execute(
            _select(_Campaign)
            .where(_Campaign.business_id == b_id)
            .order_by(_Campaign.created_at.desc())
        )
        campaigns = result.scalars().all()
        return {
            "business_id": business_id,
            "campaigns": [
                {
                    "id": str(c.id),
                    "name": c.name,
                    "status": c.status.value if hasattr(c.status, "value") else str(c.status),
                    "platform": c.platform.value if hasattr(c.platform, "value") else str(c.platform),
                    "objective": c.objective.value if hasattr(c.objective, "value") else str(c.objective),
                    "daily_budget": float(c.daily_budget) if c.daily_budget else None,
                    "platform_campaign_id": c.platform_campaign_id,
                    "is_active": c.is_active,
                    "created_at": c.created_at.isoformat() if c.created_at else "",
                }
                for c in campaigns
            ],
        }


# ── Campaign Intelligence ─────────────────────────────────────────────

@router.get("/businesses/{business_id}/analysis", response_model=CampaignHealthAnalysis)
async def analyze_campaigns(business_id: str):
    """Run Campaign Intelligence — analyze all campaigns and generate recommendations."""
    engine = CampaignIntelligenceEngine()
    try:
        analysis = await engine.analyze_business_campaigns(business_id)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/businesses/{business_id}/recommendations")
async def get_recommendations(business_id: str):
    """Get persisted recommendations for a business's campaigns."""
    from sqlalchemy import select as _select
    from ..core.database import AsyncSessionLocal as _Session
    from ..models.campaign import Campaign as _Campaign
    from ..models.health import Recommendation as _Rec
    import uuid

    try:
        b_id = uuid.UUID(business_id)
    except (ValueError, AttributeError):
        raise HTTPException(status_code=400, detail="Invalid business_id")

    async with _Session() as session:
        # Find all campaign IDs for this business
        camp_result = await session.execute(
            _select(_Campaign.id).where(_Campaign.business_id == b_id)
        )
        campaign_ids = [row[0] for row in camp_result.all()]

        if not campaign_ids:
            return {"business_id": business_id, "recommendations": []}

        rec_result = await session.execute(
            _select(_Rec)
            .where(_Rec.campaign_id.in_(campaign_ids))
            .where(_Rec.status != "dismissed")
            .order_by(_Rec.created_at.desc())
        )
        recs = rec_result.scalars().all()
        return {
            "business_id": business_id,
            "recommendations": [
                {
                    "id": str(r.id),
                    "campaign_id": str(r.campaign_id),
                    "title": r.title,
                    "description": r.description,
                    "priority": r.priority.value if hasattr(r.priority, "value") else str(r.priority),
                    "status": r.status.value if hasattr(r.status, "value") else str(r.status),
                    "category": r.category,
                    "estimated_effort": r.estimated_effort,
                    "estimated_impact": r.estimated_impact,
                    "created_at": r.created_at.isoformat() if r.created_at else "",
                }
                for r in recs
            ],
        }
