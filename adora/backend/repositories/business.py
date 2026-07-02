"""
Business repository — SQLAlchemy-backed persistence.

Accepts an optional session for Unit of Work integration.
When no session is provided, each method creates its own (standalone mode).
"""

import json
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..models.business import Business as BusinessModel
from ..models.business import BusinessDNA as BusinessDNAModel
from ..models.business import BusinessProfile as BusinessProfileModel


def _resolve_org_id(organization_id: str) -> uuid.UUID:
    """Resolve organization_id to UUID. 'default' gets a new UUID."""
    if organization_id == "default":
        return uuid.uuid4()
    try:
        return uuid.UUID(organization_id)
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid organization_id: {organization_id}")


def _resolve_uuid(value: str, field_name: str = "id") -> uuid.UUID:
    """Resolve a string to UUID or raise."""
    try:
        return uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid {field_name}: {value}")


class BusinessRepository:
    """SQLAlchemy-backed persistence for Business, Profile, and DNA."""

    def __init__(self, session: Optional[AsyncSession] = None):
        self._shared_session = session

    @asynccontextmanager
    async def _session_scope(self) -> AsyncGenerator[AsyncSession, None]:
        """Yield shared session if in UoW mode, else a new session."""
        if self._shared_session is not None:
            yield self._shared_session
        else:
            async with AsyncSessionLocal() as session:
                yield session

    async def _flush_or_commit(self, session: AsyncSession) -> None:
        """Flush in shared session mode, commit in standalone mode."""
        if self._shared_session is None:
            await session.commit()
        else:
            await session.flush()

    async def create_business(
        self,
        organization_id: str,
        name: str,
        industry: str,
        sub_industry: Optional[str] = None,
        description: Optional[str] = None,
        website_url: Optional[str] = None,
        maturity: str = "startup",
    ) -> Dict[str, Any]:
        async with self._session_scope() as session:
            org_uuid = _resolve_org_id(organization_id)
            business = BusinessModel(
                organization_id=org_uuid,
                name=name,
                industry=industry,
                sub_industry=sub_industry,
                description=description,
                website_url=website_url,
                maturity=maturity,
                is_active=True,
            )
            session.add(business)
            await self._flush_or_commit(session)
            await session.refresh(business)
            return self._business_to_dict(business)

    async def get_business(self, business_id: str) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                return None
            result = await session.execute(
                select(BusinessModel).where(BusinessModel.id == uid)
            )
            business = result.scalar_one_or_none()
            return self._business_to_dict(business) if business else None

    async def get_businesses_by_organization(
        self, organization_id: str
    ) -> List[Dict[str, Any]]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(organization_id)
            except ValueError:
                return []
            result = await session.execute(
                select(BusinessModel).where(BusinessModel.organization_id == uid)
            )
            businesses = result.scalars().all()
            return [self._business_to_dict(b) for b in businesses]

    async def update_business(
        self, business_id: str, updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                return None
            result = await session.execute(
                select(BusinessModel).where(BusinessModel.id == uid)
            )
            business = result.scalar_one_or_none()
            if not business:
                return None
            for key, value in updates.items():
                if value is not None and hasattr(business, key):
                    setattr(business, key, value)
            business.updated_at = datetime.now(timezone.utc)
            await self._flush_or_commit(session)
            await session.refresh(business)
            return self._business_to_dict(business)

    async def create_business_profile(
        self,
        business_id: str,
        social_media_links: Optional[Dict[str, str]] = None,
        onboarding_completed: bool = False,
        onboarding_step: str = "started",
    ) -> Dict[str, Any]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                uid = uuid.uuid4()
            profile = BusinessProfileModel(
                business_id=uid,
                social_media_links=BusinessRepository._json_dumps(social_media_links or {}),
                onboarding_completed=onboarding_completed,
                onboarding_step=onboarding_step,
                has_website=bool(social_media_links and len(social_media_links) > 0),
            )
            session.add(profile)
            await self._flush_or_commit(session)
            await session.refresh(profile)
            return self._profile_to_dict(profile)

    async def get_business_profile(
        self, business_id: str
    ) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                return None
            result = await session.execute(
                select(BusinessProfileModel).where(BusinessProfileModel.business_id == uid)
            )
            profile = result.scalar_one_or_none()
            return self._profile_to_dict(profile) if profile else None

    async def create_business_dna(
        self,
        business_id: str,
        voice_profile: Optional[Dict[str, Any]] = None,
        full_dna: Optional[Dict[str, Any]] = None,
        extraction_confidence: Optional[str] = None,
    ) -> Dict[str, Any]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                uid = uuid.uuid4()
            dna = BusinessDNAModel(
                business_id=uid,
                schema_version="1.0",
                extracted_at=datetime.now(timezone.utc).isoformat(),
                voice_profile=BusinessRepository._json_dumps(voice_profile),
                full_dna=BusinessRepository._json_dumps(full_dna),
                extraction_confidence=extraction_confidence,
            )
            session.add(dna)
            await self._flush_or_commit(session)
            await session.refresh(dna)
            return self._dna_to_dict(dna)

    async def get_business_dna(
        self, business_id: str
    ) -> Optional[Dict[str, Any]]:
        async with self._session_scope() as session:
            try:
                uid = uuid.UUID(business_id)
            except ValueError:
                return None
            result = await session.execute(
                select(BusinessDNAModel).where(BusinessDNAModel.business_id == uid)
            )
            dna = result.scalar_one_or_none()
            return self._dna_to_dict(dna) if dna else None

    # ── Model → Dict converters ──────────────────────────────────

    @staticmethod
    def _business_to_dict(business: BusinessModel) -> Dict[str, Any]:
        return {
            "id": str(business.id),
            "organization_id": str(business.organization_id),
            "name": business.name,
            "industry": business.industry,
            "sub_industry": business.sub_industry,
            "description": business.description,
            "website_url": business.website_url,
            "maturity": business.maturity,
            "is_active": business.is_active,
            "created_at": business.created_at.isoformat() if business.created_at else "",
            "updated_at": business.updated_at.isoformat() if business.updated_at else "",
        }

    @staticmethod
    def _profile_to_dict(profile: BusinessProfileModel) -> Dict[str, Any]:
        sml = profile.social_media_links
        if isinstance(sml, str):
            try:
                sml = json.loads(sml)
            except (json.JSONDecodeError, TypeError):
                sml = {}
        return {
            "id": str(profile.id),
            "business_id": str(profile.business_id),
            "social_media_links": sml or {},
            "onboarding_completed": profile.onboarding_completed,
            "onboarding_step": profile.onboarding_step,
            "created_at": profile.created_at.isoformat() if profile.created_at else "",
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else "",
        }

    @staticmethod
    def _json_dumps(value: Any) -> Optional[str]:
        """Serialize a value to JSON string. Safe for SQLite Text columns."""
        if value is None:
            return None
        if isinstance(value, str):
            return value
        return json.dumps(value)

    @staticmethod
    def _json_load(value: Any) -> Any:
        """Deserialize a JSON string. Returns empty dict on failure."""
        if isinstance(value, (dict, list)):
            return value
        if isinstance(value, str):
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return {}

    @staticmethod
    def _dna_to_dict(dna: BusinessDNAModel) -> Dict[str, Any]:
        return {
            "id": str(dna.id),
            "business_id": str(dna.business_id),
            "schema_version": dna.schema_version,
            "voice_profile": BusinessRepository._json_load(dna.voice_profile),
            "full_dna": BusinessRepository._json_load(dna.full_dna),
            "extraction_confidence": dna.extraction_confidence,
            "created_at": dna.created_at.isoformat() if dna.created_at else "",
            "updated_at": dna.updated_at.isoformat() if dna.updated_at else "",
        }
