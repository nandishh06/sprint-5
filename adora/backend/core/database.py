"""
Database — SQLAlchemy engine and session factory.

Provides production-grade database access using the existing domain models.
Uses SQLite for development; PostgreSQL configuration ready for production.

The @compiles directives ensure PostgreSQL-specific types (UUID, gen_random_uuid)
work correctly with SQLite during development without modifying the domain models.
"""

import os
import uuid

from sqlalchemy import event, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql import expression

from ..models.base import Base

# ── Database URL ────────────────────────────────────────────────────────────

# Use environment variable if set, otherwise default to SQLite for dev
DATABASE_URL = os.getenv(
    "ADORA_DATABASE_URL",
    "sqlite+aiosqlite:///./adora.db",
)


# ── PostgreSQL → SQLite compatibility ───────────────────────────────────────
# These @compiles directives allow models using PostgreSQL-specific types
# to work with SQLite during development without modifying the domain models.

@compiles(PG_UUID, "sqlite")
def _compile_uuid_sqlite(type_, compiler, **kw):
    """Compile postgresql.UUID as VARCHAR(36) for SQLite compatibility."""
    return "VARCHAR(36)"


@compiles(PG_UUID, "sqlite")
def _compile_uuid_sqlite_create(type_, compiler, **kw):
    """Compile postgresql.UUID for CREATE TABLE on SQLite."""
    return "VARCHAR(36)"


class gen_random_uuid(expression.FunctionElement):
    """Custom function element for gen_random_uuid()."""
    type = PG_UUID()
    inherit_cache = True


@compiles(gen_random_uuid, "sqlite")
def _compile_gen_random_uuid_sqlite(element, compiler, **kw):
    """Generate a random UUID using SQLite hex/randomblob."""
    return "(lower(hex(randomblob(16))))"


@compiles(gen_random_uuid, "postgresql")
def _compile_gen_random_uuid_pg(element, compiler, **kw):
    """Use native PostgreSQL gen_random_uuid()."""
    return "gen_random_uuid()"


# ── Engine ──────────────────────────────────────────────────────────────────

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# ── Event listeners ─────────────────────────────────────────────────────────

@event.listens_for(engine.sync_engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    """Enable WAL mode and foreign keys for SQLite."""
    import sqlite3 as _sqlite3
    if isinstance(dbapi_connection, _sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


# ── Initialization ──────────────────────────────────────────────────────────

async def init_db() -> None:
    """Create all database tables. Safe to call multiple times."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db() -> None:
    """Drop all database tables. Used in testing."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# ── Dependency ──────────────────────────────────────────────────────────────


