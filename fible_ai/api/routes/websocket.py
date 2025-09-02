"""
WebSocket routes for real-time podcast streaming.
"""
import json
import asyncio
from typing import Dict, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from fastapi.websockets import WebSocketState

from fible_ai.core.websocket_manager import connection_manager
from fible_ai.agents.conversation_manager import conversation_manager
from fible_ai.api.models import WSEventType
from fible_ai.utils.logger import get_logger
from fible_ai.utils.helpers import format_timestamp

logger = get_logger(__name__)

router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("/podcast")
async def podcast_websocket(
    websocket: WebSocket,
    client_id: Optional[str] = Query(default=None)
):
    """WebSocket endpoint for real-time podcast streaming."""

    connection_id = None

    try:
        connection_id = await connection_manager.connect(websocket, client_id)

        await connection_manager.send_personal_message(
            {
                "type": WSEventType.CONNECTION_ESTABLISHED,
                "connection_id": connection_id,
                "timestamp": format_timestamp(),
                "message": "Connected to Fible.ai podcast streaming"
            },
            connection_id
        )

        logger.info("WebSocket connection established", connection_id=connection_id)

        await handle_websocket_messages(websocket, connection_id)

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected", connection_id=connection_id)
    except Exception as e:
        logger.error("WebSocket error", connection_id=connection_id, error=str(e))

        if (connection_id and 
            websocket.client_state == WebSocketState.CONNECTED):
            try:
                await connection_manager.send_personal_message(
                    {
                        "type": WSEventType.ERROR,
                        "error": "Internal server error",
                        "timestamp": format_timestamp()
                    },
                    connection_id
                )
            except:
                pass
    finally:
        if connection_id:
            connection_manager.disconnect(connection_id)


async def handle_websocket_messages(websocket: WebSocket, connection_id: str):
    """Handle incoming WebSocket messages."""

    try:
        while True:
            try:
                message = await websocket.receive_text()
                data = json.loads(message)

                await process_websocket_message(data, connection_id)

            except json.JSONDecodeError:
                await connection_manager.send_personal_message(
                    {
                        "type": WSEventType.ERROR,
                        "error": "Invalid JSON format",
                        "timestamp": format_timestamp()
                    },
                    connection_id
                )
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error(
                    "Error processing WebSocket message",
                    connection_id=connection_id,
                    error=str(e)
                )

                await connection_manager.send_personal_message(
                    {
                        "type": WSEventType.ERROR,
                        "error": "Message processing error",
                        "timestamp": format_timestamp()
                    },
                    connection_id
                )

    except Exception as e:
        logger.error("Error in message handler", connection_id=connection_id, error=str(e))


async def process_websocket_message(data: Dict[str, Any], connection_id: str):
    """Process incoming WebSocket message."""

    message_type = data.get("type")

    if message_type == "start_podcast":
        await handle_start_podcast(data, connection_id)
    elif message_type == "ping":
        await handle_ping(data, connection_id)
    else:
        await connection_manager.send_personal_message(
            {
                "type": WSEventType.ERROR,
                "error": f"Unknown message type: {message_type}",
                "timestamp": format_timestamp()
            },
            connection_id
        )


async def handle_start_podcast(data: Dict[str, Any], connection_id: str):
    """Handle start podcast request."""

    try:
        context = data.get("context")

        if not context:
            await connection_manager.send_personal_message(
                {
                    "type": WSEventType.ERROR,
                    "error": "Context is required to start a podcast",
                    "timestamp": format_timestamp()
                },
                connection_id
            )
            return

        async def websocket_callback(update: Dict[str, Any]):
            await connection_manager.send_personal_message(update, connection_id)

        conversation_id = await conversation_manager.start_podcast_conversation(
            context=context,
            callback=websocket_callback
        )

        logger.info(
            "Started podcast via WebSocket",
            connection_id=connection_id,
            conversation_id=conversation_id
        )

    except Exception as e:
        logger.error("Error starting podcast", connection_id=connection_id, error=str(e))

        await connection_manager.send_personal_message(
            {
                "type": WSEventType.ERROR,
                "error": f"Failed to start podcast: {str(e)}",
                "timestamp": format_timestamp()
            },
            connection_id
        )


async def handle_ping(data: Dict[str, Any], connection_id: str):
    """Handle ping request."""

    await connection_manager.send_personal_message(
        {
            "type": "pong",
            "timestamp": format_timestamp(),
            "server_time": format_timestamp()
        },
        connection_id
    )
