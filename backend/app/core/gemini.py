"""Gemini client with Google Search grounding support."""

from functools import lru_cache
from typing import Optional
from urllib.parse import urlparse

from google import genai
from google.genai import types

from app.config import Settings, get_settings
from app.models import GroundingMetadata, GroundingSource, GroundingSupport


class GeminiClient:
    """Client for Gemini API with Google Search grounding."""

    def __init__(self, settings: Settings):
        """Initialize Gemini client.

        Args:
            settings: Application settings with API key
        """
        self.settings = settings
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.default_model = settings.default_model

    def query_with_grounding(
        self,
        prompt: str,
        with_grounding: bool = True,
        model: Optional[str] = None,
    ) -> dict:
        """Query Gemini with optional Google Search grounding.

        Args:
            prompt: The prompt to send
            with_grounding: Whether to enable grounding
            model: Optional model override

        Returns:
            Dict with success, text, grounding, and error fields
        """
        model_name = model or self.default_model

        try:
            config = types.GenerateContentConfig()
            if with_grounding:
                config.tools = [types.Tool(google_search=types.GoogleSearch())]

            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )

            grounding = self._extract_grounding_metadata(response)

            return {
                "success": True,
                "text": response.text,
                "grounding": grounding,
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "text": None,
                "grounding": None,
                "error": str(e),
            }

    async def query_with_grounding_async(
        self,
        prompt: str,
        with_grounding: bool = True,
        model: Optional[str] = None,
    ) -> dict:
        """Async version of query_with_grounding.

        Args:
            prompt: The prompt to send
            with_grounding: Whether to enable grounding
            model: Optional model override

        Returns:
            Dict with success, text, grounding, and error fields
        """
        model_name = model or self.default_model

        try:
            config = types.GenerateContentConfig()
            if with_grounding:
                config.tools = [types.Tool(google_search=types.GoogleSearch())]

            response = await self.client.aio.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )

            grounding = self._extract_grounding_metadata(response)

            return {
                "success": True,
                "text": response.text,
                "grounding": grounding,
                "error": None,
            }

        except Exception as e:
            return {
                "success": False,
                "text": None,
                "grounding": None,
                "error": str(e),
            }

    async def stream_with_grounding(
        self,
        prompt: str,
        with_grounding: bool = True,
        model: Optional[str] = None,
    ):
        """Stream response from Gemini with grounding.

        Yields chunks of text, then final grounding metadata.

        Args:
            prompt: The prompt to send
            with_grounding: Whether to enable grounding
            model: Optional model override

        Yields:
            Dict with chunk or final result
        """
        model_name = model or self.default_model

        try:
            config = types.GenerateContentConfig()
            if with_grounding:
                config.tools = [types.Tool(google_search=types.GoogleSearch())]

            full_text = ""

            async for chunk in await self.client.aio.models.generate_content_stream(
                model=model_name,
                contents=prompt,
                config=config,
            ):
                if chunk.text:
                    full_text += chunk.text
                    yield {"type": "chunk", "text": chunk.text, "full_text": full_text}

            # Get final response for grounding metadata
            # Note: In streaming, grounding metadata may not be available
            yield {
                "type": "complete",
                "text": full_text,
                "grounding": None,
            }

        except Exception as e:
            yield {
                "type": "error",
                "error": str(e),
            }

    def _extract_grounding_metadata(self, response) -> Optional[GroundingMetadata]:
        """Extract grounding metadata from Gemini response.

        Args:
            response: Gemini API response

        Returns:
            GroundingMetadata or None if not available
        """
        try:
            candidate = response.candidates[0] if response.candidates else None
            if not candidate:
                return None

            metadata = getattr(candidate, "grounding_metadata", None)
            if not metadata:
                return None

            # Extract sources
            sources = []
            chunks = getattr(metadata, "grounding_chunks", []) or []
            for i, chunk in enumerate(chunks):
                web = getattr(chunk, "web", None)
                if web:
                    uri = getattr(web, "uri", "") or ""
                    sources.append(
                        GroundingSource(
                            id=i,
                            uri=uri,
                            title=getattr(web, "title", "Fuente sin titulo") or "Fuente sin titulo",
                            domain=self._extract_domain(uri),
                        )
                    )

            # Extract supports
            supports = []
            grounding_supports = getattr(metadata, "grounding_supports", []) or []
            for support in grounding_supports:
                segment = getattr(support, "segment", None)
                supports.append(
                    GroundingSupport(
                        text=getattr(segment, "text", "") if segment else "",
                        start_index=getattr(segment, "start_index", 0) if segment else 0,
                        end_index=getattr(segment, "end_index", 0) if segment else 0,
                        source_indices=list(getattr(support, "grounding_chunk_indices", []) or []),
                    )
                )

            # Extract search queries
            search_queries = list(getattr(metadata, "web_search_queries", []) or [])

            # Extract search widget
            search_entry = getattr(metadata, "search_entry_point", None)
            search_widget = (
                getattr(search_entry, "rendered_content", None) if search_entry else None
            )

            return GroundingMetadata(
                search_queries=search_queries,
                sources=sources,
                supports=supports,
                search_widget=search_widget,
            )

        except Exception:
            return None

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL.

        Args:
            url: Full URL

        Returns:
            Domain without www prefix
        """
        if not url:
            return "desconocido"
        try:
            parsed = urlparse(url)
            domain = parsed.netloc or parsed.path.split("/")[0]
            return domain.replace("www.", "")
        except Exception:
            return "desconocido"

    def test_connection(self) -> dict:
        """Test the Gemini API connection.

        Returns:
            Dict with success and message
        """
        result = self.query_with_grounding('Responde solo con "OK"', with_grounding=False)
        if result["success"]:
            return {"success": True, "message": "Conexion exitosa con Gemini API"}
        return {"success": False, "message": result["error"] or "Error desconocido"}


@lru_cache
def get_gemini_client() -> GeminiClient:
    """Get cached Gemini client instance."""
    return GeminiClient(get_settings())
