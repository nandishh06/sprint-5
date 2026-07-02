"""
Alembic migrations environment — async SQLAlchemy configuration.

Discovers models from backend/models/ and supports both SQLite (dev)
and PostgreSQL (production) databases.
"""

import asyncio
import os
import re
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.ext.asyncio import create_async_engine

# Alembic Config object
config = context.config

# Set up logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ── Import models for autogenerate support ──────────────────────────────────

# This import triggers metadata creation from all domain models.
# Alembic uses Base.metadata to detect schema changes.
import sys
# Add the project root (adora/) to sys.path so `backend.models` is importable
_proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _proj_root not in sys.path:
    sys.path.insert(0, _proj_root)

from backend.models.base import Base  # noqa: E402

# Ensure all model modules are imported so they register with Base.metadata
from backend.models import (  # noqa: E402, F401
    organization, business, blueprint, campaign,
    platform, creative, tracking, health, daily_metric,
)

# ── Database URL ────────────────────────────────────────────────────────────

# Use ADORA_DATABASE_URL env var if set, otherwise use alembic.ini value
database_url = os.getenv(
    "ADORA_DATABASE_URL",
    config.get_main_option("sqlalchemy.url"),
)

# ── Target metadata ─────────────────────────────────────────────────────────

target_metadata = Base.metadata


# ── Migration functions ─────────────────────────────────────────────────────

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (generate SQL scripts)."""
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    """Run migrations against a sync connection.

    Uses render_as_batch=True for SQLite compatibility.
    Batch mode recreates tables instead of using ALTER COLUMN (unsupported by SQLite).
    """
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Run migrations using async engine."""
    # Convert async URL to sync URL for Alembic's sync connection
    sync_url = re.sub(r"\+aiosqlite", "", database_url)
    sync_url = re.sub(r"\+asyncpg", "", sync_url)

    from sqlalchemy import create_engine
    connectable = create_engine(sync_url, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        do_run_migrations(connection)

    connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in online mode."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
