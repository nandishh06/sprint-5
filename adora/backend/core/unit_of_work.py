"""
Unit of Work — Transaction coordination for the service layer.

Provides a shared SQLAlchemy session across multiple repository operations
so that the entire business transaction commits or rolls back atomically.

Usage in service layer:

    async with UnitOfWork() as uow:
        business = await uow.businesses.create_business(...)
        profile = await uow.businesses.create_business_profile(...)
        await uow.commit()

If any operation raises, the session rolls back automatically.
No partial commits.
"""

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from .database import AsyncSessionLocal
from ..repositories.business import BusinessRepository
from ..repositories.blueprint import BlueprintRepository


class UnitOfWork:
    """Atomic unit of work for the onboarding-to-blueprint pipeline.

    Opens one session. Provides repository instances bound to that session.
    On success: call commit(). On exception: automatic rollback via context manager.
    """

    def __init__(self):
        self._session: Optional[AsyncSession] = None
        self.businesses: Optional[BusinessRepository] = None
        self.blueprints: Optional[BlueprintRepository] = None

    async def __aenter__(self) -> "UnitOfWork":
        self._session = AsyncSessionLocal()
        self.businesses = BusinessRepository(session=self._session)
        self.blueprints = BlueprintRepository(session=self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._session is None:
            return
        try:
            if exc_type is not None:
                await self._session.rollback()
            else:
                await self._session.commit()
        finally:
            await self._session.close()
            self._session = None

    async def commit(self) -> None:
        """Explicit commit — call after all operations succeed."""
        if self._session is not None:
            await self._session.commit()

    async def rollback(self) -> None:
        """Explicit rollback."""
        if self._session is not None:
            await self._session.rollback()

    @property
    def session(self) -> AsyncSession:
        """The shared database session."""
        if self._session is None:
            raise RuntimeError("UnitOfWork not started — use 'async with UnitOfWork()'")
        return self._session
