"""
Campaign Sync Service — Fetches campaigns and daily metrics from ad platforms,
normalizes them into Adora's internal Campaign and DailyMetric models, and
persists them through the existing repositories.

Sync Interface (scheduler-ready):
  - sync_business_campaigns(business_id)   — sync all platforms for one business
  - get_stale_connections(max_age_hours)   — find connections due for refresh
  - sync_stale_connections(max_age_hours)  — sync all stale connections (for scheduler)
"""

import json
import logging
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..core.unit_of_work import UnitOfWork
from ..models.campaign import Campaign as CampaignModel
from ..models.campaign import CampaignObjective as ObjectiveModel
from ..models.daily_metric import DailyMetric as DailyMetricModel
from ..models.enums import (
    BiddingStrategy,
    CampaignObjectiveType,
    CampaignStatus,
    PlatformType,
)
from ..models.platform import PlatformConnection
from ..repositories.business import BusinessRepository
from .meta import MetaConnector
from .google import GoogleConnector
from .token_store import TokenStore

logger = logging.getLogger("adora.sync_service")


class CampaignSyncService:
    """Synchronizes campaigns from Meta and Google Ads into Adora's data model.

    Designed to be called by either the HTTP API or a future background scheduler.
    The data model (PlatformConnection.last_sync_at) tracks when each connection
    was last refreshed.
    """

    DEFAULT_STALE_HOURS = 6

    def __init__(
        self,
        meta_connector: Optional[MetaConnector] = None,
        google_connector: Optional[GoogleConnector] = None,
        token_store: Optional[TokenStore] = None,
        business_repo: Optional[BusinessRepository] = None,
    ):
        self.meta = meta_connector or MetaConnector()
        self.google = google_connector or GoogleConnector()
        self.token_store = token_store or TokenStore()
        self.business_repo = business_repo or BusinessRepository()

    async def sync_business_campaigns(self, business_id: str) -> Dict[str, Any]:
        """Sync all platforms for a business. Returns summary of what was synced."""
        summary: Dict[str, Any] = {"meta": {"synced": 0, "errors": 0}, "google": {"synced": 0, "errors": 0}}

        connections = await self.token_store.get_business_connections(business_id)
        for conn in connections:
            if conn["platform"] == PlatformType.META.value and conn.get("is_active"):
                meta_result = await self._sync_meta(business_id, conn)
                summary["meta"]["synced"] += meta_result.get("synced", 0)
                summary["meta"]["errors"] += meta_result.get("errors", 0)
            elif conn["platform"] == PlatformType.GOOGLE.value and conn.get("is_active"):
                google_result = await self._sync_google(business_id, conn)
                summary["google"]["synced"] += google_result.get("synced", 0)
                summary["google"]["errors"] += google_result.get("errors", 0)

        total = summary["meta"]["synced"] + summary["google"]["synced"]
        logger.info("Sync complete for business %s: %d campaigns synced", business_id[:8], total)
        return summary

    async def _sync_meta(self, business_id: str, conn: Dict[str, Any]) -> Dict[str, int]:
        """Sync campaigns from Meta for a single connection."""
        tokens = await self.token_store.get_tokens(conn["id"])
        if not tokens or not tokens.get("access_token"):
            return {"synced": 0, "errors": 1}

        access_token = tokens["access_token"]
        account_id = tokens.get("account_id", "")
        if not account_id:
            return {"synced": 0, "errors": 1}

        try:
            raw_campaigns = await self.meta.get_campaigns(access_token, account_id)
        except Exception as e:
            logger.error("Failed to fetch Meta campaigns: %s", e)
            return {"synced": 0, "errors": 1}

        synced = 0
        for raw in raw_campaigns:
            try:
                await self._persist_meta_campaign(business_id, conn["id"], raw, access_token)
                synced += 1
            except Exception as e:
                logger.error("Failed to persist Meta campaign %s: %s", raw.get("id"), e)

        return {"synced": synced, "errors": len(raw_campaigns) - synced}

    async def _sync_google(self, business_id: str, conn: Dict[str, Any]) -> Dict[str, int]:
        """Sync campaigns from Google Ads for a single connection."""
        tokens = await self.token_store.get_tokens(conn["id"])
        if not tokens or not tokens.get("access_token"):
            return {"synced": 0, "errors": 1}

        access_token = tokens["access_token"]
        customer_id = tokens.get("account_id", "")
        if not customer_id:
            return {"synced": 0, "errors": 1}

        try:
            raw_campaigns = await self.google.get_campaigns(access_token, customer_id)
        except Exception as e:
            logger.error("Failed to fetch Google campaigns: %s", e)
            return {"synced": 0, "errors": 1}

        campaign_ids = [c["id"] for c in raw_campaigns]

        # Fetch metrics for all campaigns
        try:
            raw_metrics = await self.google.get_campaign_metrics(
                access_token, customer_id, campaign_ids,
                since=None, until=None,
            )
        except Exception as e:
            logger.warning("Failed to fetch Google metrics: %s", e)
            raw_metrics = []

        synced = 0
        for raw in raw_campaigns:
            try:
                campaign_metrics = [m for m in raw_metrics if m.get("campaign_id") == raw["id"]]
                await self._persist_google_campaign(business_id, conn["id"], raw, campaign_metrics)
                synced += 1
            except Exception as e:
                logger.error("Failed to persist Google campaign %s: %s", raw.get("id"), e)

        return {"synced": synced, "errors": len(raw_campaigns) - synced}

    async def _persist_meta_campaign(
        self, business_id: str, connection_id: str, raw: Dict[str, Any], access_token: str
    ) -> None:
        """Normalize and persist a Meta campaign into the domain model."""
        async with AsyncSessionLocal() as session:
            b_id = uuid.UUID(business_id) if _valid_uuid(business_id) else None

            status = self._map_meta_status(raw.get("status", ""))
            objective = self._map_meta_objective(raw.get("objective", ""))

            existing = await session.execute(
                select(CampaignModel).where(
                    CampaignModel.business_id == b_id,
                    CampaignModel.platform_campaign_id == str(raw.get("id", "")),
                )
            )
            campaign = existing.scalar_one_or_none()

            if campaign:
                campaign.status = status
                campaign.name = raw.get("name", campaign.name)
                campaign.daily_budget = Decimal(str(raw.get("daily_budget", 0))) / 100 if raw.get("daily_budget") else None
            else:
                campaign = CampaignModel(
                    business_id=b_id,
                    name=raw.get("name", "Unknown"),
                    status=status,
                    objective=objective,
                    platform=PlatformType.META,
                    platform_campaign_id=str(raw.get("id", "")),
                    daily_budget=Decimal(str(raw.get("daily_budget", 0))) / 100 if raw.get("daily_budget") else None,
                    bidding_strategy=BiddingStrategy.LOWEST_COST,
                    platform_settings=json.dumps(raw),
                )
                session.add(campaign)

            await session.flush()
            await session.refresh(campaign)

            # Fetch and persist daily metrics
            try:
                raw_insights = await self.meta.get_campaign_insights(
                    access_token, raw.get("id", ""),
                    since=None, until=None,
                )
                for insight in raw_insights:
                    await self._upsert_daily_metric(session, str(campaign.id), insight)
            except Exception as e:
                logger.warning("Failed to fetch insights for Meta campaign %s: %s", raw.get("id"), e)

            await session.commit()

    async def _persist_google_campaign(
        self, business_id: str, connection_id: str, raw: Dict[str, Any], metrics: List[Dict[str, Any]]
    ) -> None:
        """Normalize and persist a Google campaign into the domain model."""
        async with AsyncSessionLocal() as session:
            b_id = uuid.UUID(business_id) if _valid_uuid(business_id) else None

            status = self._map_google_status(raw.get("status", ""))
            objective = self._map_channel_to_objective(raw.get("channel_type", ""))
            daily_budget = Decimal(str(raw.get("daily_budget", 0))) if raw.get("daily_budget") else None

            existing = await session.execute(
                select(CampaignModel).where(
                    CampaignModel.business_id == b_id,
                    CampaignModel.platform_campaign_id == str(raw.get("id", "")),
                )
            )
            campaign = existing.scalar_one_or_none()

            if campaign:
                campaign.status = status
                campaign.name = raw.get("name", campaign.name)
                campaign.daily_budget = daily_budget
            else:
                campaign = CampaignModel(
                    business_id=b_id,
                    name=raw.get("name", "Unknown"),
                    status=status,
                    objective=objective,
                    platform=PlatformType.GOOGLE,
                    platform_campaign_id=str(raw.get("id", "")),
                    daily_budget=daily_budget,
                    bidding_strategy=self._map_google_bidding(raw.get("bidding_strategy", "")),
                    start_date=raw.get("start_date"),
                    end_date=raw.get("end_date"),
                    platform_settings=json.dumps(raw),
                )
                session.add(campaign)

            await session.flush()
            await session.refresh(campaign)

            # Persist daily metrics
            for m in metrics:
                await self._upsert_daily_metric_from_google(session, str(campaign.id), m)

            await session.commit()

    async def _upsert_daily_metric(self, session: AsyncSession, campaign_id: str, insight: Dict[str, Any]) -> None:
        """Upsert a daily metric row from Meta insight data."""
        try:
            cid = uuid.UUID(campaign_id)
        except (ValueError, AttributeError):
            return

        date = insight.get("date_start", "")
        if not date:
            return

        # Parse Meta actions into conversion counts
        actions = insight.get("actions", [])
        conversions = sum(int(a.get("value", 0)) for a in actions if a.get("action_type") in ("PURCHASE", "LEAD", "COMPLETE_REGISTRATION"))
        conversion_value = sum(float(a.get("value", 0)) for a in actions if a.get("action_type") == "PURCHASE")

        spend = float(insight.get("spend", 0))

        result = await session.execute(
            select(DailyMetricModel).where(
                DailyMetricModel.campaign_id == cid,
                DailyMetricModel.date == date,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.impressions = int(insight.get("impressions", 0))
            existing.clicks = int(insight.get("clicks", 0))
            existing.spend = Decimal(str(spend)) if spend else None
            existing.conversions = conversions
            existing.conversion_value = Decimal(str(conversion_value)) if conversion_value else None
            existing.ctr = float(insight.get("ctr", 0))
            existing.cpc = float(insight.get("cpc", 0))
            existing.cpm = float(insight.get("cpm", 0))
            existing.frequency = float(insight.get("frequency", 0))
            existing.reach = int(insight.get("reach", 0))
            existing.data_source = "meta"
        else:
            metric = DailyMetricModel(
                campaign_id=cid,
                date=date,
                impressions=int(insight.get("impressions", 0)),
                clicks=int(insight.get("clicks", 0)),
                spend=Decimal(str(spend)) if spend else None,
                conversions=conversions or None,
                conversion_value=Decimal(str(conversion_value)) if conversion_value else None,
                ctr=float(insight.get("ctr", 0)),
                cpc=float(insight.get("cpc", 0)),
                cpm=float(insight.get("cpm", 0)),
                frequency=float(insight.get("frequency", 0)),
                reach=int(insight.get("reach", 0)),
                data_source="meta",
            )
            session.add(metric)

    async def _upsert_daily_metric_from_google(self, session: AsyncSession, campaign_id: str, metric_data: Dict[str, Any]) -> None:
        """Upsert a daily metric row from Google Ads metric data."""
        try:
            cid = uuid.UUID(campaign_id)
        except (ValueError, AttributeError):
            return

        date = metric_data.get("date", "")
        if not date:
            return

        result = await session.execute(
            select(DailyMetricModel).where(
                DailyMetricModel.campaign_id == cid,
                DailyMetricModel.date == date,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            existing.impressions = metric_data.get("impressions")
            existing.clicks = metric_data.get("clicks")
            existing.spend = Decimal(str(metric_data.get("cost", 0))) if metric_data.get("cost") else None
            existing.conversions = int(metric_data.get("conversions", 0)) or None
            existing.conversion_value = Decimal(str(metric_data.get("conversion_value", 0))) if metric_data.get("conversion_value") else None
            existing.ctr = metric_data.get("ctr")
            existing.cpc = metric_data.get("cpc")
            existing.cpa = metric_data.get("cpa")
            existing.roas = metric_data.get("roas")
            existing.data_source = "google"
        else:
            metric = DailyMetricModel(
                campaign_id=cid,
                date=date,
                impressions=metric_data.get("impressions"),
                clicks=metric_data.get("clicks"),
                spend=Decimal(str(metric_data.get("cost", 0))) if metric_data.get("cost") else None,
                conversions=int(metric_data.get("conversions", 0)) or None,
                conversion_value=Decimal(str(metric_data.get("conversion_value", 0))) if metric_data.get("conversion_value") else None,
                ctr=metric_data.get("ctr"),
                cpc=metric_data.get("cpc"),
                cpa=metric_data.get("cpa"),
                roas=metric_data.get("roas"),
                data_source="google",
            )
            session.add(metric)

    # ── Status/Objective mappers ──────────────────────────────────

    @staticmethod
    def _map_meta_status(status: str) -> CampaignStatus:
        mapping = {"ACTIVE": CampaignStatus.ACTIVE, "PAUSED": CampaignStatus.PAUSED,
                    "DELETED": CampaignStatus.ARCHIVED, "IN_REVIEW": CampaignStatus.READY}
        return mapping.get(status, CampaignStatus.DRAFT)

    @staticmethod
    def _map_google_status(status: str) -> CampaignStatus:
        mapping = {"ENABLED": CampaignStatus.ACTIVE, "PAUSED": CampaignStatus.PAUSED,
                    "REMOVED": CampaignStatus.ARCHIVED}
        return mapping.get(status, CampaignStatus.DRAFT)

    @staticmethod
    def _map_meta_objective(objective: str) -> CampaignObjectiveType:
        mapping = {"AWARENESS": CampaignObjectiveType.AWARENESS, "TRAFFIC": CampaignObjectiveType.TRAFFIC,
                    "ENGAGEMENT": CampaignObjectiveType.ENGAGEMENT, "LEAD_GENERATION": CampaignObjectiveType.LEADS,
                    "SALES": CampaignObjectiveType.SALES}
        return mapping.get(objective, CampaignObjectiveType.AWARENESS)

    @staticmethod
    def _map_channel_to_objective(channel: str) -> CampaignObjectiveType:
        mapping = {"SEARCH": CampaignObjectiveType.LEADS, "DISPLAY": CampaignObjectiveType.AWARENESS,
                    "VIDEO": CampaignObjectiveType.AWARENESS, "SHOPPING": CampaignObjectiveType.SALES,
                    "PERFORMANCE_MAX": CampaignObjectiveType.SALES}
        return mapping.get(channel, CampaignObjectiveType.AWARENESS)

    @staticmethod
    def _map_google_bidding(strategy: str) -> BiddingStrategy:
        mapping = {"TARGET_CPA": BiddingStrategy.TARGET_CPA, "TARGET_ROAS": BiddingStrategy.TARGET_ROAS,
                    "MAXIMIZE_CONVERSIONS": BiddingStrategy.MAXIMIZE_CONVERSIONS,
                    "MAXIMIZE_CLICKS": BiddingStrategy.MAXIMIZE_CLICKS,
                    "MANUAL_CPC": BiddingStrategy.MANUAL_CPC}
        return mapping.get(strategy, BiddingStrategy.LOWEST_COST)


    # ── Scheduler Interface (future background worker) ────────────────

    @staticmethod
    async def get_stale_connections(max_age_hours: int = 6) -> List[Dict[str, Any]]:
        """Find active connections that haven't been synced within max_age_hours.

        This is the entry point for a future background scheduler.
        The scheduler calls this, then calls sync_business_campaigns() for each
        unique business_id.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(PlatformConnection)
                .where(
                    PlatformConnection.is_active == True,
                    PlatformConnection.status == "connected",
                )
            )
            connections = result.scalars().all()
            stale = []
            for conn in connections:
                last_sync = conn.last_sync_at or datetime.min.replace(tzinfo=timezone.utc)
                if last_sync < cutoff:
                    stale.append({
                        "connection_id": str(conn.id),
                        "business_id": str(conn.business_id),
                        "platform": conn.platform,
                        "last_sync_at": last_sync.isoformat() if last_sync else None,
                    })
            return stale

    async def sync_stale_connections(self, max_age_hours: int = 6) -> Dict[str, Any]:
        """Sync all stale connections. Returns summary per business.

        Designed to be called by a cron/scheduler on a fixed interval.
        Calls sync_business_campaigns for each unique business with stale connections.
        """
        stale = await self.get_stale_connections(max_age_hours)
        business_ids = list(set(c["business_id"] for c in stale))
        results = {}
        for b_id in business_ids:
            results[b_id] = await self.sync_business_campaigns(b_id)
        return {
            "businesses_synced": len(business_ids),
            "connections_stale": len(stale),
            "results": results,
        }


def _valid_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except (ValueError, AttributeError):
        return False
