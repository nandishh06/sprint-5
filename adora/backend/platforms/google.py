"""
Google Ads Connector — OAuth flow and API client for Google Ads API.

Handles OAuth 2.0 authorization, token refresh, and campaign/metrics
fetching via the Google Ads API (REST interface).
"""

import json
import logging
import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import httpx

from .token_store import TokenStore

logger = logging.getLogger("adora.google_connector")

GOOGLE_OAUTH_AUTHORIZE = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_OAUTH_TOKEN = "https://oauth2.googleapis.com/token"
GOOGLE_ADS_API = "https://googleads.googleapis.com/v18"

# Scopes for Google Ads + Google Analytics read access
GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/adwords",
    "https://www.googleapis.com/auth/analytics.readonly",
]


class GoogleConnector:
    """OAuth and API client for Google Ads."""

    def __init__(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        redirect_uri: Optional[str] = None,
        developer_token: Optional[str] = None,
        token_store: Optional[TokenStore] = None,
    ):
        self.client_id = client_id or os.getenv("GOOGLE_CLIENT_ID", "")
        self.client_secret = client_secret or os.getenv("GOOGLE_CLIENT_SECRET", "")
        self.redirect_uri = redirect_uri or os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8000/api/v1/platforms/google/callback")
        self.developer_token = developer_token or os.getenv("GOOGLE_DEVELOPER_TOKEN", "")
        self.token_store = token_store or TokenStore()

    def get_authorization_url(self, state: str = "") -> str:
        """Generate OAuth authorization URL for Google Ads."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(GOOGLE_SCOPES),
            "response_type": "code",
            "access_type": "offline",
            "prompt": "consent",
            "state": state,
        }
        return f"{GOOGLE_OAUTH_AUTHORIZE}?{urlencode(params)}"

    async def exchange_code(self, business_id: str, authorization_code: str) -> Dict[str, Any]:
        """Exchange authorization code for tokens and store them."""
        async with httpx.AsyncClient() as client:
            resp = await client.post(GOOGLE_OAUTH_TOKEN, data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "redirect_uri": self.redirect_uri,
                "code": authorization_code,
                "grant_type": "authorization_code",
            })
            data = resp.raise_for_status().json()

        access_token = data.get("access_token", "")
        refresh_token = data.get("refresh_token", "")
        expires_in = data.get("expires_in", 3600)

        # Fetch customer IDs accessible with this token
        customer_ids = await self._get_customer_ids(access_token)
        platform_account_id = customer_ids[0] if customer_ids else None

        connection_id = await self.token_store.store_tokens(
            business_id=business_id,
            platform="google",
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
            platform_account_id=platform_account_id,
            metadata={"customer_ids": customer_ids, "scopes": GOOGLE_SCOPES},
        )

        return {"connection_id": connection_id, "customer_ids": customer_ids}

    async def refresh_tokens(self, connection_id: str) -> Optional[Dict[str, Any]]:
        """Refresh a Google OAuth token using its refresh_token.

        Google refresh tokens don't expire unless revoked, so this is
        the permanent auth mechanism.
        """
        tokens = await self.token_store.get_tokens(connection_id)
        if not tokens:
            return None

        refresh_token = tokens.get("refresh_token")
        if not refresh_token:
            logger.warning("No refresh_token available for Google connection %s", connection_id[:8])
            return None

        async with httpx.AsyncClient() as client:
            resp = await client.post(GOOGLE_OAUTH_TOKEN, data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            })
            data = resp.raise_for_status().json()

        new_access = data.get("access_token", "")
        new_expires_in = data.get("expires_in", 3600)
        if not new_access:
            logger.warning("Google token refresh returned no access_token")
            return None

        from sqlalchemy import select as _select
        from ..core.database import AsyncSessionLocal as _Session
        from ..models.platform import PlatformConnection as _PC
        from .token_store import _obfuscate as _enc

        async with _Session() as session:
            try:
                cid = uuid.UUID(connection_id)
            except (ValueError, AttributeError):
                return None
            result = await session.execute(_select(_PC).where(_PC.id == cid))
            conn = result.scalar_one_or_none()
            if conn:
                conn.access_token = _enc(new_access)
                conn.token_expires_at = datetime.now(timezone.utc) + timedelta(seconds=new_expires_in)
                await session.commit()
                logger.info("Refreshed Google token for connection %s", connection_id[:8])

        return await self.token_store.get_tokens(connection_id)

    async def get_campaigns(self, access_token: str, customer_id: str) -> List[Dict[str, Any]]:
        """Fetch campaigns for a Google Ads customer using GAQL query."""
        cid = customer_id.replace("-", "")
        url = f"{GOOGLE_ADS_API}/customers/{cid}/googleAds:search"

        query = """
            SELECT
              campaign.id, campaign.name, campaign.status, campaign.advertising_channel_type,
              campaign.start_date, campaign.end_date, campaign.optimization_score,
              campaign.optimization_score_uuid,
              campaign_budget.amount_micros, campaign.bidding_strategy_type
            FROM campaign
            WHERE campaign.status != 'REMOVED'
            ORDER BY campaign.name
        """

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json={"query": query.strip()}, headers={
                "Authorization": f"Bearer {access_token}",
                "developer-token": self.developer_token,
                "login-customer-id": cid,
            })
            data = resp.raise_for_status().json()
            return [
                {
                    "id": r["campaign"]["id"],
                    "name": r["campaign"]["name"],
                    "status": r["campaign"]["status"],
                    "channel_type": r["campaign"].get("advertisingChannelType", ""),
                    "daily_budget": int(r.get("campaignBudget", {}).get("amountMicros", 0)) / 1_000_000,
                    "bidding_strategy": r["campaign"].get("biddingStrategyType", ""),
                    "start_date": r["campaign"].get("startDate", ""),
                    "end_date": r["campaign"].get("endDate", ""),
                }
                for r in data.get("results", [])
            ]

    async def get_campaign_metrics(
        self,
        access_token: str,
        customer_id: str,
        campaign_ids: List[str],
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch daily metrics for specific campaigns."""
        cid = customer_id.replace("-", "")
        url = f"{GOOGLE_ADS_API}/customers/{cid}/googleAds:search"

        id_list = ", ".join(campaign_ids)
        date_condition = ""
        if since:
            date_condition = f"AND segments.date BETWEEN '{since}' AND '{until or since}'"

        query = f"""
            SELECT
              campaign.id, campaign.name,
              segments.date,
              metrics.impressions, metrics.clicks, metrics.cost_micros,
              metrics.conversions, metrics.conversions_value,
              metrics.ctr, metrics.average_cpc, metrics.cost_per_conversion,
              metrics.all_conversions_value_per_cost
            FROM campaign
            WHERE campaign.id IN ({id_list})
            {date_condition}
            ORDER BY segments.date
        """

        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json={"query": query.strip()}, headers={
                "Authorization": f"Bearer {access_token}",
                "developer-token": self.developer_token,
                "login-customer-id": cid,
            })
            data = resp.raise_for_status().json()
            return [
                {
                    "campaign_id": r["campaign"]["id"],
                    "campaign_name": r["campaign"]["name"],
                    "date": r["segments"]["date"],
                    "impressions": int(r["metrics"].get("impressions", 0)),
                    "clicks": int(r["metrics"].get("clicks", 0)),
                    "cost": float(r["metrics"].get("costMicros", 0)) / 1_000_000,
                    "conversions": float(r["metrics"].get("conversions", 0)),
                    "conversion_value": float(r["metrics"].get("conversionsValue", 0)),
                    "ctr": float(r["metrics"].get("ctr", 0) * 100),
                    "cpc": float(r["metrics"].get("averageCpc", 0)) / 1_000_000,
                    "cpa": float(r["metrics"].get("costPerConversion", 0)) / 1_000_000 if r["metrics"].get("costPerConversion") else None,
                    "roas": float(r["metrics"].get("allConversionsValuePerCost", 0)),
                }
                for r in data.get("results", [])
            ]

    async def _get_customer_ids(self, access_token: str) -> List[str]:
        """Fetch accessible Google Ads customer IDs for this token."""
        url = f"{GOOGLE_ADS_API}/customers:listAccessibleCustomers"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers={
                "Authorization": f"Bearer {access_token}",
                "developer-token": self.developer_token,
            })
            data = resp.raise_for_status().json()
            return [
                r["resourceName"].split("/")[-1]
                for r in data.get("resourceNames", [])
            ]
