"""Chat service with session management."""

import uuid
from datetime import datetime
from typing import Optional

from app.core import get_gemini_client
from app.models import (
    ChatSession,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    GroundingMetadata,
)


# Default system prompt for course design assistant
DEFAULT_SYSTEM_PROMPT = """
Eres un asistente experto en diseno de cursos y programas de educacion ejecutiva para el mercado latinoamericano.

Tu rol es ayudar a disenar cursos que:
1. Compitan con los mejores programas de la region (CENTRUM, ESAN, TEC de Monterrey, Platzi)
2. Sigan las mejores practicas de diseno instruccional
3. Incluyan actividades practicas con herramientas reales
4. Sean relevantes para el mercado laboral actual

Cuando el usuario proporcione informacion sobre un curso, ayuda a:
- Definir objetivos de aprendizaje claros
- Estructurar el contenido en talleres
- Sugerir actividades practicas
- Identificar herramientas relevantes

Usa informacion actualizada del mercado educativo cuando sea necesario.
"""


class ChatService:
    """Service for managing chat sessions and messages."""

    def __init__(self):
        """Initialize chat service."""
        self.sessions: dict[str, ChatSession] = {}
        self.gemini = get_gemini_client()

    def create_session(
        self,
        system_prompt: Optional[str] = None,
        enable_grounding: bool = True,
    ) -> ChatSession:
        """Create a new chat session.

        Args:
            system_prompt: Optional custom system prompt
            enable_grounding: Whether to enable grounding

        Returns:
            New ChatSession
        """
        session_id = str(uuid.uuid4())
        session = ChatSession(
            id=session_id,
            system_prompt=system_prompt or DEFAULT_SYSTEM_PROMPT,
            history=[],
            enable_grounding=enable_grounding,
            created_at=datetime.now(),
        )
        self.sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get a session by ID.

        Args:
            session_id: Session ID

        Returns:
            ChatSession or None
        """
        return self.sessions.get(session_id)

    async def send_message(self, request: ChatRequest) -> ChatResponse:
        """Send a message and get a response.

        Args:
            request: Chat request with message

        Returns:
            ChatResponse with assistant reply
        """
        # Get or create session
        if request.session_id and request.session_id in self.sessions:
            session = self.sessions[request.session_id]
        else:
            session = self.create_session(
                system_prompt=request.system_prompt,
                enable_grounding=request.enable_grounding,
            )

        # Build full prompt with history
        prompt = self._build_prompt(session, request.message)

        # Query Gemini
        result = await self.gemini.query_with_grounding_async(
            prompt,
            with_grounding=session.enable_grounding,
        )

        if not result["success"]:
            return ChatResponse(
                success=False,
                error=result["error"],
                session_id=session.id,
            )

        # Add messages to history
        session.history.append(
            ChatMessage(
                role="user",
                content=request.message,
                timestamp=datetime.now(),
            )
        )
        session.history.append(
            ChatMessage(
                role="assistant",
                content=result["text"],
                grounding=result["grounding"],
                timestamp=datetime.now(),
            )
        )

        return ChatResponse(
            success=True,
            text=result["text"],
            grounding=result["grounding"],
            session_id=session.id,
        )

    def _build_prompt(self, session: ChatSession, new_message: str) -> str:
        """Build prompt with conversation history.

        Args:
            session: Current session
            new_message: New user message

        Returns:
            Complete prompt string
        """
        prompt = session.system_prompt + "\n\n"

        # Add recent history (last 10 turns)
        recent_history = session.history[-20:]  # 20 messages = 10 turns
        for msg in recent_history:
            role = "USUARIO" if msg.role == "user" else "ASISTENTE"
            prompt += f"{role}: {msg.content}\n\n"

        prompt += f"USUARIO: {new_message}\n\nASISTENTE:"
        return prompt

    def get_session_sources(self, session_id: str) -> list:
        """Get all unique sources from a session.

        Args:
            session_id: Session ID

        Returns:
            List of unique sources
        """
        session = self.sessions.get(session_id)
        if not session:
            return []

        seen_uris = set()
        sources = []

        for msg in session.history:
            if msg.grounding and msg.grounding.sources:
                for source in msg.grounding.sources:
                    if source.uri not in seen_uris:
                        seen_uris.add(source.uri)
                        sources.append(source)

        return sources

    def clear_session(self, session_id: str) -> bool:
        """Clear a session's history.

        Args:
            session_id: Session ID

        Returns:
            True if session was found and cleared
        """
        if session_id in self.sessions:
            self.sessions[session_id].history = []
            return True
        return False

    def delete_session(self, session_id: str) -> bool:
        """Delete a session.

        Args:
            session_id: Session ID

        Returns:
            True if session was deleted
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False


# Singleton instance
_chat_service: Optional[ChatService] = None


def get_chat_service() -> ChatService:
    """Get chat service singleton."""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service
