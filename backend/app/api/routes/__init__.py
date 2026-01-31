"""API routes."""

from .health import router as health_router
from .chat import router as chat_router
from .research import router as research_router
from .courses import router as courses_router

__all__ = ["health_router", "chat_router", "research_router", "courses_router"]
