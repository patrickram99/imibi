"""Research service for market analysis."""

from typing import AsyncGenerator, Optional

from app.models import ResearchRequest, ResearchResult
from app.crew import ResearchCrew


class ResearchService:
    """Service for executing market research."""

    def __init__(self):
        """Initialize research service."""
        self.crew = ResearchCrew()

    async def execute(self, request: ResearchRequest) -> ResearchResult:
        """Execute full market research.

        Args:
            request: Research request parameters

        Returns:
            Complete research results
        """
        return await self.crew.execute(request)

    async def execute_with_stream(
        self,
        request: ResearchRequest,
    ) -> AsyncGenerator[dict, None]:
        """Execute research with progress streaming.

        Args:
            request: Research request parameters

        Yields:
            Progress events and final result
        """
        async for event in self.crew.execute_with_progress(request):
            yield event


# Singleton instance
_research_service: Optional[ResearchService] = None


def get_research_service() -> ResearchService:
    """Get research service singleton."""
    global _research_service
    if _research_service is None:
        _research_service = ResearchService()
    return _research_service
