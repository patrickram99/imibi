"""Pydantic models for API request/response schemas."""

from .schemas import (
    # Course models
    CourseInput,
    Workshop,
    PracticalActivity,
    Curriculum,
    CurriculumMetadata,
    # Research models
    Competitor,
    MarketTopic,
    ResearchResult,
    GroundingSource,
    GroundingMetadata,
    # Chat models
    ChatMessage,
    ChatSession,
    ChatRequest,
    ChatResponse,
    # Request/Response models
    ResearchRequest,
    ResearchProgressEvent,
    GenerateCurriculumRequest,
    EditWorkshopRequest,
    ValidationResult,
    ValidationError,
    HealthResponse,
)

__all__ = [
    "CourseInput",
    "Workshop",
    "PracticalActivity",
    "Curriculum",
    "CurriculumMetadata",
    "Competitor",
    "MarketTopic",
    "ResearchResult",
    "GroundingSource",
    "GroundingMetadata",
    "ChatMessage",
    "ChatSession",
    "ChatRequest",
    "ChatResponse",
    "ResearchRequest",
    "ResearchProgressEvent",
    "GenerateCurriculumRequest",
    "EditWorkshopRequest",
    "ValidationResult",
    "ValidationError",
    "HealthResponse",
]
