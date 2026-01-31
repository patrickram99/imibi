"""Server-Sent Events (SSE) helpers for streaming responses."""

import asyncio
import json
from typing import AsyncGenerator, Any
from sse_starlette.sse import EventSourceResponse


async def create_sse_response(
    generator: AsyncGenerator[dict, None],
    event_type: str = "message",
) -> EventSourceResponse:
    """Create an SSE response from an async generator.

    Args:
        generator: Async generator yielding dict events
        event_type: Default event type for SSE messages

    Returns:
        EventSourceResponse for streaming
    """

    async def event_stream():
        try:
            async for event in generator:
                event_name = event.pop("event", event_type)
                yield {
                    "event": event_name,
                    "data": json.dumps(event, ensure_ascii=False),
                }
        except asyncio.CancelledError:
            # Client disconnected
            pass
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)}, ensure_ascii=False),
            }

    return EventSourceResponse(event_stream())


def format_progress_event(
    phase: str,
    progress: int,
    message: str | None = None,
    data: dict | None = None,
) -> dict:
    """Format a progress event for SSE streaming.

    Args:
        phase: Current phase name
        progress: Progress percentage (0-100)
        message: Optional status message
        data: Optional additional data

    Returns:
        Dict formatted for SSE
    """
    event = {
        "event": "progress",
        "phase": phase,
        "progress": progress,
    }
    if message:
        event["message"] = message
    if data:
        event["data"] = data
    return event


def format_complete_event(result: Any) -> dict:
    """Format a completion event for SSE streaming.

    Args:
        result: The final result data

    Returns:
        Dict formatted for SSE
    """
    return {
        "event": "complete",
        "result": result if isinstance(result, dict) else result.model_dump(),
    }


def format_error_event(error: str) -> dict:
    """Format an error event for SSE streaming.

    Args:
        error: Error message

    Returns:
        Dict formatted for SSE
    """
    return {
        "event": "error",
        "error": error,
    }
