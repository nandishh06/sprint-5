"""
Token Store — Stores and refreshes OAuth tokens for platform connections.

Uses the existing PlatformConnection and MetaConnection/GoogleConnection models.
Tokens are base64-encoded for storage. In production, use a proper secrets
manager (e.g., AWS Secrets Manager, HashiCorp Vault) with server-side encryption.
"""

import base64
import json
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import AsyncSessionLocal
from ..models.enums import PlatformConnectionStatus, PlatformType
from ..models.platform import (
    GoogleConnection,
    MetaConnection,
    PlatformConnection,
)

logger = logging.getLogger("adora.token_store")


def _obfuscate(plaintext: str) -> str:
    """Base64-encode with a simple XOR offset using the secret key.

    This is NOT production-grade encryption. It prevents casual exposure
    of tokens in logs/dumps. Production deployments should use a secrets
    manager and database-level encryption.
    """
    if not plaintext:
        return ""
    key = os.getenv("ADORA_SECRET_KEY", "adora-dev-key").encode("utf-8")
    data = plaintext.encode("utf-8")
    obfuscated = bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))
    return base64.urlsafe_b64encode(obfuscated).decode("utf-8")


def _deobfuscate(ciphertext: str) -> str:
    if not ciphertext:
        return ""
    try:
        key = os.getenv("ADORA_SECRET_KEY", "adora-dev-key").encode("utf-8")
        data = base64.urlsafe_b64decode(ciphertext.encode("utf-8"))
        deobfuscated = bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))
        return deobfuscated.decode("utf-8")
    except Exception:
        logger.warning("Failed to deobfuscate token — returning empty")
        return ""


class TokenStore:
    """Persists and refreshes platform OAuth tokens via the domain model."""

    async def store_tokens(
        self,
        business_id: str,
        platform: str,
        access_token: str,
        refresh_token: Optional[str] = None,
        expires_in: Optional[int] = None,
        platform_account_id: Optional[str] = None,
        platform_user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Store encrypted OAuth tokens and create/update a PlatformConnection."""
        async with AsyncSessionLocal() as session:
            try:
                b_id = uuid.UUID(business_id)
            except (ValueError, AttributeError):
                raise ValueError(f"Invalid business_id: {business_id}")

            expires_at = None
            if expires_in:
                expires_at = datetime.now(timezone.utc).replace(second=0, microsecond=0)

            conn = PlatformConnection(
                business_id=b_id,
                platform=platform,
                status=PlatformConnectionStatus.CONNECTED,
                account_id=platform_account_id,
                access_token=_obfuscate(access_token),
                refresh_token=_obfuscate(refresh_token) if refresh_token else None,
                token_expires_at=expires_at,
                platform_user_id=platform_user_id,
                platform_metadata=json.dumps(metadata) if metadata else None,
                is_active=True,
                last_sync_at=datetime.now(timezone.utc),
            )
            session.add(conn)
            await session.flush()
            await session.refresh(conn)

            # Create platform-specific config record
            if platform == PlatformType.META.value:
                meta_config = MetaConnection(
                    platform_connection_id=conn.id,
                    app_id=os.getenv("META_APP_ID", ""),
                )
                session.add(meta_config)
            elif platform == PlatformType.GOOGLE.value:
                google_config = GoogleConnection(
                    platform_connection_id=conn.id,
                )
                session.add(google_config)

            await session.commit()
            logger.info("Stored tokens for platform=%s business=%s", platform, business_id[:8])
            return str(conn.id)

    async def get_tokens(self, connection_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve decrypted tokens for a connection."""
        async with AsyncSessionLocal() as session:
            try:
                cid = uuid.UUID(connection_id)
            except (ValueError, AttributeError):
                return None

            result = await session.execute(
                select(PlatformConnection).where(PlatformConnection.id == cid)
            )
            conn = result.scalar_one_or_none()
            if not conn:
                return None

            return {
                "connection_id": str(conn.id),
                "business_id": str(conn.business_id),
                "platform": conn.platform,
                "status": conn.status.value if hasattr(conn.status, "value") else str(conn.status),
                "account_id": conn.account_id,
                "access_token": _deobfuscate(conn.access_token) if conn.access_token else None,
                "refresh_token": _deobfuscate(conn.refresh_token) if conn.refresh_token else None,
                "token_expires_at": conn.token_expires_at.isoformat() if conn.token_expires_at else None,
                "platform_user_id": conn.platform_user_id,
                "platform_metadata": conn.platform_metadata,
                "is_active": conn.is_active,
                "last_sync_at": conn.last_sync_at.isoformat() if conn.last_sync_at else None,
            }

    async def refresh_tokens(self, connection_id: str) -> Optional[Dict[str, Any]]:
        """Refresh an expiring token using the platform's refresh flow.

        This base implementation returns None — platform-specific subclasses
        (MetaConnector, GoogleConnector) override this with their refresh logic.
        """
        return await self.get_tokens(connection_id)

    async def get_business_connections(self, business_id: str) -> list:
        """Get all platform connections for a business."""
        async with AsyncSessionLocal() as session:
            try:
                b_id = uuid.UUID(business_id)
            except (ValueError, AttributeError):
                return []

            result = await session.execute(
                select(PlatformConnection)
                .where(PlatformConnection.business_id == b_id)
                .order_by(PlatformConnection.created_at.desc())
            )
            connections = result.scalars().all()
            return [
                {
                    "id": str(c.id),
                    "platform": c.platform,
                    "status": c.status.value if hasattr(c.status, "value") else str(c.status),
                    "account_id": c.account_id,
                    "account_name": c.account_name,
                    "is_active": c.is_active,
                    "last_sync_at": c.last_sync_at.isoformat() if c.last_sync_at else None,
                    "created_at": c.created_at.isoformat() if c.created_at else "",
                }
                for c in connections
            ]

    async def disconnect(self, connection_id: str) -> bool:
        """Mark a platform connection as revoked."""
        async with AsyncSessionLocal() as session:
            try:
                cid = uuid.UUID(connection_id)
            except (ValueError, AttributeError):
                return False

            result = await session.execute(
                select(PlatformConnection).where(PlatformConnection.id == cid)
            )
            conn = result.scalar_one_or_none()
            if not conn:
                return False

            conn.status = PlatformConnectionStatus.REVOKED
            conn.is_active = False
            await session.commit()
            return True
