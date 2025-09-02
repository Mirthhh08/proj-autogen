"""
Utility functions for Fible.ai application.
"""
import asyncio
import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta


def generate_session_id() -> str:
    """Generate a unique session ID."""
    return f"session_{uuid.uuid4().hex[:8]}_{int(datetime.now().timestamp())}"


def generate_conversation_id() -> str:
    """Generate a unique conversation ID."""
    return f"conv_{uuid.uuid4().hex[:12]}"


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Format datetime to ISO string."""
    if dt is None:
        dt = datetime.now()
    return dt.isoformat()


def parse_context_text(text: str) -> Dict[str, Any]:
    """Parse and validate context text input."""
    if not text or not text.strip():
        raise ValueError("Context text cannot be empty")

    return {
        "content": text.strip(),
        "word_count": len(text.split()),
        "character_count": len(text),
        "created_at": format_timestamp()
    }


def validate_agent_response(response: str) -> bool:
    """Validate agent response format and content."""
    if not response or not isinstance(response, str):
        return False
    return len(response.strip()) > 0 and len(response) < 10000


class ConversationState:
    """Track conversation state and metadata."""

    def __init__(self, context: str):
        self.conversation_id = generate_conversation_id()
        self.context = context
        self.messages: List[Dict[str, Any]] = []
        self.created_at = datetime.now()
        self.last_activity = self.created_at
        self.is_active = True
        self.turn_count = 0

    def add_message(self, speaker: str, content: str) -> None:
        """Add a message to the conversation."""
        message = {
            "id": uuid.uuid4().hex[:8],
            "speaker": speaker,
            "content": content,
            "timestamp": format_timestamp(),
            "turn": self.turn_count
        }

        self.messages.append(message)
        self.last_activity = datetime.now()
        self.turn_count += 1

    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get conversation summary."""
        return {
            "conversation_id": self.conversation_id,
            "context": self.context,
            "message_count": len(self.messages),
            "turn_count": self.turn_count,
            "duration": (self.last_activity - self.created_at).total_seconds(),
            "created_at": format_timestamp(self.created_at),
            "last_activity": format_timestamp(self.last_activity),
            "is_active": self.is_active
        }

    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if conversation has expired."""
        return (datetime.now() - self.last_activity) > timedelta(minutes=timeout_minutes)
