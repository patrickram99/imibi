"""Research API endpoints."""

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from app.models import ResearchRequest, ResearchResult
from app.services.research_service import get_research_service
from app.api.sse import create_sse_response

router = APIRouter(prefix="/api/research", tags=["research"])


@router.post("/execute", response_model=ResearchResult)
async def execute_research(request: ResearchRequest) -> ResearchResult:
    """Execute full market research.

    This endpoint runs the complete 4-phase research process:
    1. Competitor analysis
    2. Content/topics analysis
    3. Trends analysis
    4. Synthesis

    Args:
        request: Research request with course info

    Returns:
        Complete ResearchResult
    """
    service = get_research_service()

    try:
        return await service.execute(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def stream_research(request: ResearchRequest) -> EventSourceResponse:
    """Execute research with SSE progress streaming.

    Streams progress events as the research executes:
    - event: progress - Phase updates with progress percentage
    - event: complete - Final results

    Args:
        request: Research request with course info

    Returns:
        EventSourceResponse for SSE streaming
    """
    service = get_research_service()

    async def generate():
        try:
            async for event in service.execute_with_stream(request):
                yield event
        except Exception as e:
            yield {
                "event": "error",
                "error": str(e),
            }

    return await create_sse_response(generate())
