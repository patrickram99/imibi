"""Custom CrewAI tools using Gemini with Google Search grounding."""

from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool

from app.core import get_gemini_client


class GeminiSearchInput(BaseModel):
    """Input schema for Gemini grounding search."""

    query: str = Field(
        description="The search query to send to Gemini with Google Search grounding"
    )


class GeminiGroundingTool(BaseTool):
    """Tool for searching with Gemini Google Search grounding.

    This tool uses Gemini's native Google Search capability to provide
    grounded, real-time information about educational markets in LATAM.
    """

    name: str = "gemini_grounded_search"
    description: str = (
        "Busca informacion actualizada usando Gemini con Google Search. "
        "Util para investigar mercados educativos, competidores, precios, "
        "y tendencias en LATAM. Devuelve informacion con fuentes verificables."
    )
    args_schema: Type[BaseModel] = GeminiSearchInput

    def _run(self, query: str) -> str:
        """Execute grounded search synchronously.

        Args:
            query: Search query

        Returns:
            Grounded response text with source information
        """
        client = get_gemini_client()
        result = client.query_with_grounding(query, with_grounding=True)

        if not result["success"]:
            return f"Error en busqueda: {result['error']}"

        text = result["text"] or ""

        # Append source information if available
        grounding = result.get("grounding")
        if grounding and grounding.sources:
            text += "\n\n---\nFuentes consultadas:\n"
            for source in grounding.sources[:5]:  # Limit to 5 sources
                text += f"- [{source.title}]({source.uri})\n"

        return text

    async def _arun(self, query: str) -> str:
        """Execute grounded search asynchronously.

        Args:
            query: Search query

        Returns:
            Grounded response text with source information
        """
        client = get_gemini_client()
        result = await client.query_with_grounding_async(query, with_grounding=True)

        if not result["success"]:
            return f"Error en busqueda: {result['error']}"

        text = result["text"] or ""

        # Append source information if available
        grounding = result.get("grounding")
        if grounding and grounding.sources:
            text += "\n\n---\nFuentes consultadas:\n"
            for source in grounding.sources[:5]:
                text += f"- [{source.title}]({source.uri})\n"

        return text


class GeminiGenerateInput(BaseModel):
    """Input schema for Gemini content generation."""

    prompt: str = Field(description="The prompt for content generation")


class GeminiGenerateTool(BaseTool):
    """Tool for generating content with Gemini (no grounding).

    Used for structured content generation like curriculum creation
    where real-time search is not needed.
    """

    name: str = "gemini_generate"
    description: str = (
        "Genera contenido estructurado usando Gemini. "
        "Util para crear planes de estudio, talleres, y contenido educativo. "
        "No usa busqueda web, solo el conocimiento del modelo."
    )
    args_schema: Type[BaseModel] = GeminiGenerateInput

    def _run(self, prompt: str) -> str:
        """Generate content synchronously.

        Args:
            prompt: Generation prompt

        Returns:
            Generated content
        """
        client = get_gemini_client()
        result = client.query_with_grounding(prompt, with_grounding=False)

        if not result["success"]:
            return f"Error en generacion: {result['error']}"

        return result["text"] or ""

    async def _arun(self, prompt: str) -> str:
        """Generate content asynchronously.

        Args:
            prompt: Generation prompt

        Returns:
            Generated content
        """
        client = get_gemini_client()
        result = await client.query_with_grounding_async(prompt, with_grounding=False)

        if not result["success"]:
            return f"Error en generacion: {result['error']}"

        return result["text"] or ""
