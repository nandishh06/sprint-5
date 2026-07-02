"""
Test configuration — initializes database before test session.

Uses in-memory SQLite for isolation and speed.
"""
import asyncio
import os

os.environ.setdefault("ADORA_DATABASE_URL", "sqlite+aiosqlite://")


def pytest_sessionstart(session):
    """Create all tables before tests run."""
    from ..core.database import init_db
    asyncio.run(init_db())
