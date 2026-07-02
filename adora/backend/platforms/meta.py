"""
Meta Ads Connector — OAuth flow, token refresh, and API client for the Meta Graph API.

Handles:
- OAuth authorization URL generation
- Token exchange (authorization code → access + refresh tokens)
- Automatic token refresh
- Campaign and ad account data fetching
- Daily metrics sync
"""

import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import httpx

from .token_store import TokenStore

logger = logging.getLogger("adora.meta_connector")

META_OAUTH_AUTHORIZE = "https://www.facebook.com/v21.0/dialog/oauth"
META_OAUTH_TOKEN = "https://graph.facebook.com/v21.0/oauth/access_token"
META_GRAPH_API = "https://graph.facebook.com/v21.0"

# Scopes needed for ads management
META_SCOPES = [
    "ads_management",
    "ads_read",
    "business_management",
    "pages_show_list",
    "pages_read_engagement",
]


class MetaConnector:
    """OAuth and API client for Meta Ads (Facebook + Instagram)."""

    def __init__(
        self,
        app_id: Optional[str] = None,
        app_secret: Optional[str] = None,
        redirect_uri: Optional[str] = None,
        token_store: Optional[TokenStore] = None,
    ):
        self.app_id = app_id or os.getenv("META_APP_ID", "")
        self.app_secret = app_secret or os.getenv("META_APP_SECRET", "")
        self.redirect_uri = redirect_uri or os.getenv("META_REDIRECT_URI", "http://localhost:8000/api/v1/platforms/meta/callback")
        self.token_store = token_store or TokenStore()

    def get_authorization_url(self, state: str = "") -> str:
        """Generate the OAuth authorization URL for Meta.

        The business owner visits this URL to authorize Adora.
        After authorization, Meta redirects to the callback URL with a code.
        """
        params = {
            "client_id": self.app_id,
            "redirect_uri": self.redirect_uri,
            "scope": ",".join(META_SCOPES),
            "response_type": "code",
            "state": state,
        }
        return f"{META_OAUTH_AUTHORIZE}?{urlencode(params)}"

    async def exchange_code(self, business_id: str, authorization_code: str) -> Dict[str, Any]:
        """Exchange an authorization code for access/refresh tokens and store them.

        This is called by the OAuth callback endpoint after the user authorizes.
        """
        async with httpx.AsyncClient() as client:
            resp = await client.get(META_OAUTH_TOKEN, params={
                "client_id": self.app_id,
                "client_secret": self.app_secret,
                "redirect_uri": self.redirect_uri,
                "code": authorization_code,
            })
            data = resp.raise_for_status().json()

        access_token = data.get("access_token", "")
        refresh_token = data.get("refresh_token", "")
        expires_in = data.get("expires_in")

        # Fetch the user's ad accounts to get their account ID
        ad_accounts = await self._get_ad_accounts(access_token)
        platform_account_id = ad_accounts[0]["account_id"] if ad_accounts else None
        platform_user_id = data.get("user_id")

        connection_id = await self.token_store.store_tokens(
            business_id=business_id,
            platform="meta",
            access_token=access_token,
            refresh_token=refresh_token or None,
            expires_in=expires_in,
            platform_account_id=platform_account_id,
            platform_user_id=platform_user_id,
            metadata={"scopes": META_SCOPES, "ad_account_count": len(ad_accounts)},
        )

        return {"connection_id": connection_id, "ad_accounts": ad_accounts}

    async def refresh_tokens(self, connection_id: str) -> Optional[Dict[str, Any]]:
        """Refresh an expiring Meta token.

        Meta long-lived tokens (60-day) can be exchanged for new ones
        using the `fb_exchange_token` grant type before they expire.
        """
        tokens = await self.token_store.get_tokens(connection_id)
        if not tokens or not tokens.get("access_token"):
            return None

        async with httpx.AsyncClient() as client:
            resp = await client.get(META_OAUTH_TOKEN, params={
                "grant_type": "fb_exchange_token",
                "client_id": self.app_id,
                "client_secret": self.app_secret,
                "fb_exchange_token": tokens["access_token"],
            })
            data = resp.raise_for_status().json()

        new_access = data.get("access_token", "")
        new_expires_in = data.get("expires_in")
        if not new_access:
            logger.warning("Meta token refresh returned no access_token")
            return None

        # Update token in the database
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
                if new_expires_in:
                    conn.token_expires_at = datetime.now(timezone.utc).replace(second=0, microsecond=0)
                await session.commit()
                logger.info("Refreshed Meta token for connection %s", connection_id[:8])

        return await self.token_store.get_tokens(connection_id)

    async def get_campaigns(self, access_token: str, ad_account_id: str) -> List[Dict[str, Any]]:
        """Fetch all campaigns for a Meta ad account."""
        account_id = ad_account_id.replace("act_", "") if ad_account_id.startswith("act_") else ad_account_id
        url = f"{META_GRAPH_API}/act_{account_id}/campaigns"

        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params={
                "access_token": access_token,
                "fields": "id,name,status,objective,daily_budget,lifetime_budget,budget_remaining,"
                          "start_time,stop_time,created_time,updated_time,biddings_strategy",
            })
            data = resp.raise_for_status().json()
            return data.get("data", [])

    async def get_campaign_insights(
        self,
        access_token: str,
        campaign_id: str,
        since: Optional[str] = None,
        until: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch daily insights (metrics) for a Meta campaign."""
        url = f"{META_GRAPH_API}/{campaign_id}/insights"

        params: Dict[str, Any] = {
            "access_token": access_token,
            "fields": "campaign_id,campaign_name,date_start,date_stop,impressions,clicks,spend,"
                      "actions,action_values,ctr,cpc,cpm,frequency,reach",
            "level": "campaign",
            "time_increment": 1,
        }
        if since:
            params["time_range"] = json.dumps({"since": since, "until": until or since})

        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params=params)
            data = resp.raise_for_status().json()
            results = data.get("data", [])

            # Fetch next pages
            all_results = list(results)
            while data.get("paging", {}).get("next"):
                resp = await client.get(data["paging"]["next"])
                data = resp.raise_for_status().json()
                all_results.extend(data.get("data", []))

            return all_results

    async def _get_ad_accounts(self, access_token: str) -> List[Dict[str, Any]]:
        """Fetch the user's accessible ad accounts."""
        url = f"{META_GRAPH_API}/me/adaccounts"
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, params={
                "access_token": access_token,
                "fields": "id,name,account_status,currency,amount_spent",
            })
            data = resp.raise_for_status().json()
            return [
                {
                    "account_id": a.get("id", ""),
                    "account_name": a.get("name", ""),
                    "status": a.get("account_status"),
                    "currency": a.get("currency"),
                }
                for a in data.get("data", [])
            ]
