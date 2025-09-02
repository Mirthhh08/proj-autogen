"""
FastAPI routes for podcast generation endpoints.
"""
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse

from fible_ai.api.models import (
    PodcastContextRequest,
    PodcastResponse,
    StatsResponse,
    HealthResponse
)
from fible_ai.api.dependencies import (
    get_request_context,
    validate_conversation_context,
    check_ollama_availability,
    get_system_health
)
from fible_ai.agents.conversation_manager import conversation_manager
from fible_ai.core.conversation_engine import conversation_engine
from fible_ai.core.websocket_manager import connection_manager
from fible_ai.utils.logger import get_logger
from fible_ai.config import settings

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/podcast", tags=["podcast"])


@router.post("/create", response_model=PodcastResponse)
async def create_podcast(
    request: PodcastContextRequest,
    context: Dict[str, Any] = Depends(get_request_context)
) -> PodcastResponse:
    """Create a new podcast conversation between AI agents."""

    try:
        # Check Ollama availability
        await check_ollama_availability()

        # Validate context
        validated_context = await validate_conversation_context(request.context)

        logger.info(
            "Creating podcast",
            context_length=len(validated_context)
        )

        # Start the conversation
        conversation_id = await conversation_manager.start_podcast_conversation(
            context=validated_context
        )

        return PodcastResponse(
            success=True,
            conversation_id=conversation_id,
            message="Podcast conversation started successfully"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error creating podcast", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create podcast: {str(e)}"
        )


@router.get("/stats", response_model=StatsResponse)
async def get_stats() -> StatsResponse:
    """Get application statistics."""

    try:
        conversation_stats = conversation_engine.get_stats()
        connection_stats = connection_manager.get_stats()
        manager_stats = conversation_manager.get_stats()

        return StatsResponse(
            active_conversations=conversation_stats.get("active_conversations", 0),
            total_connections=connection_stats.get("total_connections", 0),
            active_sessions=manager_stats.get("active_sessions", 0)
        )

    except Exception as e:
        logger.error("Error getting stats", error=str(e))
        return StatsResponse(
            active_conversations=0,
            total_connections=0,
            active_sessions=0
        )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""

    try:
        health_info = await get_system_health()

        return HealthResponse(
            status=health_info.get("status", "unknown"),
            version=settings.app_version,
            ollama_available=health_info.get("ollama_available", False)
        )

    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return HealthResponse(
            status="unhealthy",
            version=settings.app_version,
            ollama_available=False
        )
