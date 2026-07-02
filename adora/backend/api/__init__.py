"""API layer for HTTP endpoints."""

from .routes import router as api_router

__all__ = ["api_router"]