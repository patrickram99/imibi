"""Health check endpoint."""

from datetime import datetime
from fastapi import APIRouter, Depends

from app import __version__
from app.config import Settings, get_settings
from app.models import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Check API health and configuration status."""
    return HealthResponse(
        status="ok",
        version=__version__,
        gemini_configured=bool(settings.gemini_api_key),
        timestamp=datetime.now(),
    )
