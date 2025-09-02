"""
Core conversation engine for managing AI agent conversations.
"""
from typing import Dict, Any, Optional
from fible_ai.utils.helpers import ConversationState
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


class ConversationEngine:
    """Core engine for managing AI agent conversations."""

    def __init__(self):
        self.active_conversations: Dict[str, ConversationState] = {}

    def get_conversation(self, conversation_id: str) -> Optional[ConversationState]:
        """Get conversation state by ID."""
        return self.active_conversations.get(conversation_id)

    def get_stats(self) -> Dict[str, Any]:
        """Get conversation engine statistics."""
        active_count = sum(1 for conv in self.active_conversations.values() if conv.is_active)

        return {
            "total_conversations": len(self.active_conversations),
            "active_conversations": active_count,
            "completed_conversations": len(self.active_conversations) - active_count
        }


# Global conversation engine instance
conversation_engine = ConversationEngine()
