"""
FastAPI dependencies for Fible.ai application.
"""
from typing import Dict, Any
from fastapi import HTTPException, status
from fible_ai.config import settings
from fible_ai.core.ollama_client import ollama_client
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


async def get_request_context() -> Dict[str, Any]:
    """Get request context information."""
    return {
        "app_name": settings.app_name,
        "version": settings.app_version,
        "environment": "development" if settings.debug else "production"
    }


async def validate_conversation_context(context: str) -> str:
    """Validate conversation context."""

    if not context or not context.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Context cannot be empty"
        )

    context = context.strip()

    if len(context) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Context must be at least 10 characters long"
        )

    if len(context) > 5000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Context cannot exceed 5000 characters"
        )

    return context


async def check_ollama_availability() -> None:
    """Check if Ollama is available."""

    is_available = await ollama_client.is_available()

    if not is_available:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Ollama service is not available. Please ensure Ollama is running."
        )


async def get_system_health() -> Dict[str, Any]:
    """Get system health information."""

    try:
        ollama_available = await ollama_client.is_available()

        health_info = {
            "status": "healthy" if ollama_available else "degraded",
            "ollama_configured": True,
            "ollama_available": ollama_available,
            "debug_mode": settings.debug,
            "max_conversation_turns": settings.max_conversation_turns,
            "conversation_timeout": settings.conversation_timeout
        }

        return health_info

    except Exception as e:
        logger.error("Health check failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Health check failed"
        )
