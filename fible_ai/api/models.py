"""
Pydantic models for Fible.ai API.
"""
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, validator


class PodcastContextRequest(BaseModel):
    """Request model for creating a podcast conversation."""

    context: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="The context or topic for the podcast conversation"
    )

    @validator('context')
    def validate_context(cls, v):
        if not v.strip():
            raise ValueError('Context cannot be empty or only whitespace')
        return v.strip()


class PodcastMessage(BaseModel):
    """Model for a single podcast message."""

    id: str
    speaker: str = Field(..., description="The speaker (Host or Guest)")
    content: str = Field(..., description="The message content")
    timestamp: str = Field(..., description="ISO timestamp of the message")
    turn: Optional[int] = Field(default=None, description="Turn number in conversation")


class ConversationSummary(BaseModel):
    """Model for conversation summary."""

    conversation_id: str
    context: str
    message_count: int
    turn_count: int
    duration: float = Field(..., description="Duration in seconds")
    created_at: str
    last_activity: str
    is_active: bool


class PodcastResponse(BaseModel):
    """Response model for podcast creation."""

    success: bool
    conversation_id: str
    message: str = Field(default="Podcast conversation started successfully")


class ConversationResponse(BaseModel):
    """Response model for conversation data."""

    conversation_id: str
    messages: List[PodcastMessage]
    summary: ConversationSummary
    is_active: bool


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str = Field(default="healthy")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    version: str
    ollama_available: bool = Field(default=False)


class StatsResponse(BaseModel):
    """Application statistics response model."""

    active_conversations: int
    total_connections: int
    active_sessions: int


class ErrorResponse(BaseModel):
    """Standard error response model."""

    success: bool = False
    error: str = Field(..., description="Error message")


# WebSocket event types
class WSEventType:
    """WebSocket event type constants."""

    CONVERSATION_STARTED = "conversation_started"
    MESSAGE = "message"
    STATUS = "status"
    CONVERSATION_ENDED = "conversation_ended"
    CONVERSATION_ERROR = "conversation_error"
    CONNECTION_ESTABLISHED = "connection_established"
    ERROR = "error"
