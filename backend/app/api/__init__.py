"""
AI-Agents for Medical Diagnostics - API Package
"""
from app.api.diagnose import router as diagnose_router
from app.api.history import router as history_router

__all__ = ["diagnose_router", "history_router"]
