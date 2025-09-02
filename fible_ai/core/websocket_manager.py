"""
WebSocket connection manager for real-time podcast streaming.
"""
import json
import asyncio
from typing import Dict, List, Any, Optional, Set
from fastapi import WebSocket, WebSocketDisconnect
from fible_ai.utils.logger import get_logger
from fible_ai.utils.helpers import generate_session_id, format_timestamp

logger = get_logger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time podcast streaming."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_metadata: Dict[str, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket, connection_id: Optional[str] = None) -> str:
        """Accept and register a new WebSocket connection."""
        await websocket.accept()

        if connection_id is None:
            connection_id = generate_session_id()

        self.active_connections[connection_id] = websocket
        self.connection_metadata[connection_id] = {
            "connected_at": format_timestamp(),
            "last_activity": format_timestamp()
        }

        logger.info(
            "WebSocket connected",
            connection_id=connection_id,
            total_connections=len(self.active_connections)
        )

        return connection_id

    def disconnect(self, connection_id: str) -> None:
        """Remove a WebSocket connection."""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
            del self.connection_metadata[connection_id]

            logger.info(
                "WebSocket disconnected",
                connection_id=connection_id,
                total_connections=len(self.active_connections)
            )

    async def send_personal_message(self, message: Dict[str, Any], connection_id: str) -> bool:
        """Send a message to a specific connection."""
        if connection_id not in self.active_connections:
            return False

        try:
            websocket = self.active_connections[connection_id]
            await websocket.send_text(json.dumps(message))

            if connection_id in self.connection_metadata:
                self.connection_metadata[connection_id]["last_activity"] = format_timestamp()

            return True
        except Exception as e:
            logger.error(
                "Failed to send personal message",
                connection_id=connection_id,
                error=str(e)
            )
            self.disconnect(connection_id)
            return False

    def get_stats(self) -> Dict[str, Any]:
        """Get connection manager statistics."""
        return {
            "total_connections": len(self.active_connections)
        }


# Global connection manager instance
connection_manager = ConnectionManager()
