"""Pydantic schemas matching frontend data contracts."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# =============================================================================
# Grounding & Sources
# =============================================================================


class GroundingSource(BaseModel):
    """A source from Gemini grounding."""

    id: int
    uri: str
    title: str
    domain: str


class GroundingSupport(BaseModel):
    """Text segment with source references."""

    text: str
    start_index: int = Field(alias="startIndex", default=0)
    end_index: int = Field(alias="endIndex", default=0)
    source_indices: list[int] = Field(alias="sourceIndices", default_factory=list)

    model_config = {"populate_by_name": True}


class GroundingMetadata(BaseModel):
    """Grounding metadata from Gemini response."""

    search_queries: list[str] = Field(alias="searchQueries", default_factory=list)
    sources: list[GroundingSource] = Field(default_factory=list)
    supports: list[GroundingSupport] = Field(default_factory=list)
    search_widget: Optional[str] = Field(alias="searchWidget", default=None)

    model_config = {"populate_by_name": True}


# =============================================================================
# Research Models
# =============================================================================


class Competitor(BaseModel):
    """A competitor course identified during research."""

    institucion: str
    nombre_curso: Optional[str] = None
    duracion: Optional[str] = None
    precio: Optional[str] = None
    url: Optional[str] = None
    fuente_titulo: Optional[str] = None
    fuente_url: Optional[str] = None


class MarketTopic(BaseModel):
    """A topic identified from market research."""

    nombre: str
    justificacion: Optional[str] = None
    frecuencia: Optional[str] = "Media"
    fuente: Optional[str] = None


class ResearchStats(BaseModel):
    """Statistics about the research process."""

    total_fuentes: int = 0
    competidores_encontrados: int = 0
    temas_identificados: int = 0
    tendencias_identificadas: int = 0
    timestamp: Optional[str] = None


class ResearchResult(BaseModel):
    """Complete research results."""

    competidores: list[Competitor] = Field(default_factory=list)
    temas_mercado: list[MarketTopic] = Field(default_factory=list)
    precios_referencia: list[dict] = Field(default_factory=list)
    tendencias: list[str] = Field(default_factory=list)
    fuentes: list[GroundingSource] = Field(default_factory=list)
    stats: Optional[ResearchStats] = None


class ResearchRequest(BaseModel):
    """Request to execute market research."""

    nombre_curso: str
    temas_tentativos: str
    pais_objetivo: str = "LATAM"


class ResearchProgressEvent(BaseModel):
    """SSE event for research progress updates."""

    phase: str
    progress: int
    message: Optional[str] = None
    data: Optional[dict] = None


# =============================================================================
# Course Models
# =============================================================================


class PracticalActivity(BaseModel):
    """Practical activity for a workshop."""

    nombre: str
    herramienta_principal: str
    objetivos: list[str] = Field(min_length=1)
    entregables: list[str] = Field(min_length=1)


class Workshop(BaseModel):
    """A single workshop in the curriculum."""

    numero_taller: int
    nombre_taller: str
    duracion: str = "16 horas sincronicas + 2 horas asincronicas"
    formato: str = "Online en vivo, interactivo"
    objetivo_general: str
    temas: list[str] = Field(min_length=5, max_length=5)
    actividad_practica: PracticalActivity


class CurriculumMetadata(BaseModel):
    """Metadata for a generated curriculum."""

    total_horas_sincronicas: int
    total_horas_asincronicas: int
    nivel: str = "Ejecutivo"
    fecha_generacion: Optional[str] = None
    investigacion_incluida: bool = False
    fuentes_utilizadas: int = 0


class Curriculum(BaseModel):
    """Complete curriculum structure."""

    codigo_curso: str
    nombre_curso: str
    talleres: list[Workshop]
    metadata: CurriculumMetadata


class CourseInput(BaseModel):
    """Input for course generation."""

    codigo_curso: str
    nombre_curso: str
    temas_tentativos: str
    cantidad_talleres: int = Field(ge=1, le=12)
    talleres_prehechos: list[Workshop] = Field(default_factory=list)


class GenerateCurriculumRequest(BaseModel):
    """Request to generate a curriculum."""

    course_input: CourseInput
    research: Optional[ResearchResult] = None


class EditWorkshopRequest(BaseModel):
    """Request to edit a workshop with feedback."""

    workshop: Workshop
    feedback: str


# =============================================================================
# Chat Models
# =============================================================================


class ChatMessage(BaseModel):
    """A single chat message."""

    role: str  # "user" | "assistant"
    content: str
    grounding: Optional[GroundingMetadata] = None
    timestamp: Optional[datetime] = None


class ChatSession(BaseModel):
    """A chat session with history."""

    id: str
    system_prompt: str
    history: list[ChatMessage] = Field(default_factory=list)
    enable_grounding: bool = True
    created_at: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Request to send a chat message."""

    message: str
    session_id: Optional[str] = None
    system_prompt: Optional[str] = None
    enable_grounding: bool = True


class ChatResponse(BaseModel):
    """Response from a chat message."""

    success: bool
    text: Optional[str] = None
    grounding: Optional[GroundingMetadata] = None
    error: Optional[str] = None
    session_id: str


# =============================================================================
# Validation Models
# =============================================================================


class ValidationError(BaseModel):
    """A single validation error."""

    field: str
    message: str
    severity: str = "error"  # "error" | "warning"


class ValidationResult(BaseModel):
    """Result of curriculum validation."""

    valid: bool
    errors: list[ValidationError] = Field(default_factory=list)
    warnings: list[ValidationError] = Field(default_factory=list)


# =============================================================================
# Health Check
# =============================================================================


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    version: str
    gemini_configured: bool
    timestamp: datetime = Field(default_factory=datetime.now)
