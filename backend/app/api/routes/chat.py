"""Chat API endpoints."""

from fastapi import APIRouter, HTTPException

from app.models import ChatRequest, ChatResponse, ChatSession
from app.services.chat_service import get_chat_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/sessions", response_model=ChatSession)
async def create_session(
    system_prompt: str | None = None,
    enable_grounding: bool = True,
) -> ChatSession:
    """Create a new chat session.

    Args:
        system_prompt: Optional custom system prompt
        enable_grounding: Whether to enable Google Search grounding

    Returns:
        New ChatSession
    """
    service = get_chat_service()
    return service.create_session(
        system_prompt=system_prompt,
        enable_grounding=enable_grounding,
    )


@router.get("/sessions/{session_id}", response_model=ChatSession)
async def get_session(session_id: str) -> ChatSession:
    """Get a chat session by ID.

    Args:
        session_id: Session ID

    Returns:
        ChatSession
    """
    service = get_chat_service()
    session = service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/sessions/{session_id}/messages", response_model=ChatResponse)
async def send_message(session_id: str, message: str) -> ChatResponse:
    """Send a message to an existing session.

    Args:
        session_id: Session ID
        message: User message

    Returns:
        ChatResponse with assistant reply
    """
    service = get_chat_service()
    request = ChatRequest(
        message=message,
        session_id=session_id,
    )
    return await service.send_message(request)


@router.post("/messages", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Send a chat message (creates session if needed).

    Args:
        request: Chat request with message and optional session_id

    Returns:
        ChatResponse with assistant reply and session_id
    """
    service = get_chat_service()
    return await service.send_message(request)


@router.get("/sessions/{session_id}/sources")
async def get_session_sources(session_id: str) -> list:
    """Get all sources from a session's conversation.

    Args:
        session_id: Session ID

    Returns:
        List of GroundingSource objects
    """
    service = get_chat_service()
    return service.get_session_sources(session_id)


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str) -> dict:
    """Delete a chat session.

    Args:
        session_id: Session ID

    Returns:
        Success status
    """
    service = get_chat_service()
    if service.delete_session(session_id):
        return {"success": True, "message": "Session deleted"}
    raise HTTPException(status_code=404, detail="Session not found")


@router.post("/sessions/{session_id}/clear")
async def clear_session(session_id: str) -> dict:
    """Clear a session's history.

    Args:
        session_id: Session ID

    Returns:
        Success status
    """
    service = get_chat_service()
    if service.clear_session(session_id):
        return {"success": True, "message": "Session history cleared"}
    raise HTTPException(status_code=404, detail="Session not found")
