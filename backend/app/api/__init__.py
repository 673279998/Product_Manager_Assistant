"""
API routes for the application
"""
from .config import router as config_router
from .documents import router as documents_router

__all__ = ["config_router", "documents_router"]
