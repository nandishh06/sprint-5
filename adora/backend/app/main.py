"""
FastAPI application entry point for Adora.

Production-ready configuration:
- CORS origins configurable via ADORA_CORS_ORIGINS env var
- Rate limiting on onboarding endpoint
- Structured request logging
- Database tables created on startup (dev) / Alembic migrations (prod)
"""

import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from ..api.routes import router as api_router
from ..core.database import init_db

# ── Structured logging ───────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("adora")


# ── Rate limiter ─────────────────────────────────────────────────────

limiter = Limiter(key_func=get_remote_address)


# ── Lifespan ─────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(application: FastAPI):
    """Initialize database tables on startup."""
    logger.info("Initializing database schema")
    await init_db()
    yield


# ── App ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="Adora — AI Growth Operating System",
    description="Business Intelligence Engine API. "
    "Transforms raw onboarding data into structured Business Intelligence.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ── CORS — configurable via environment variable ─────────────────────

cors_origins = os.getenv("ADORA_CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SlowAPIMiddleware)


# ── Request logging middleware ───────────────────────────────────────

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log every request with method, path, status, and duration."""
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    logger.info(
        "%s %s -> %d (%.3fs)",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )
    return response


# ── Routes ───────────────────────────────────────────────────────────

app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Adora API",
        "version": "0.1.0",
        "engine": "Business Intelligence",
        "docs": "/docs",
    }
