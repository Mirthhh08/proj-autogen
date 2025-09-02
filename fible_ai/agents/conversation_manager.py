"""
Conversation manager that integrates agents with the conversation engine.
"""
import asyncio
from typing import Dict, Any, Optional, Callable
from fible_ai.agents.agent_factory import agent_factory
from fible_ai.agents.host_agent import PodcastHostAgent
from fible_ai.agents.guest_agent import PodcastGuestAgent
from fible_ai.utils.logger import get_logger
from fible_ai.utils.helpers import ConversationState, format_timestamp

logger = get_logger(__name__)


class ConversationManager:
    """Manages podcast conversations with Llama agents."""

    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    async def start_podcast_conversation(
        self,
        context: str,
        callback: Optional[Callable] = None
    ) -> str:
        """Start a new podcast conversation with Llama agents."""

        try:
            host_agent, guest_agent = await agent_factory.create_podcast_agents()

            session_id = f"session_{len(self.active_sessions)}_{int(asyncio.get_event_loop().time())}"

            self.active_sessions[session_id] = {
                "host_agent": host_agent,
                "guest_agent": guest_agent,
                "context": context,
                "created_at": format_timestamp(),
                "conversation_id": None
            }

            conversation_id = await self._start_conversation(
                session_id, context, host_agent, guest_agent, callback
            )

            self.active_sessions[session_id]["conversation_id"] = conversation_id

            logger.info(
                "Started podcast conversation",
                session_id=session_id,
                conversation_id=conversation_id
            )

            return conversation_id

        except Exception as e:
            logger.error("Error starting podcast conversation", error=str(e))
            raise

    async def _start_conversation(
        self,
        session_id: str,
        context: str,
        host_agent: PodcastHostAgent,
        guest_agent: PodcastGuestAgent,
        callback: Optional[Callable] = None
    ) -> str:
        """Start conversation flow with Llama agents."""

        conversation_state = ConversationState(context)
        conversation_id = conversation_state.conversation_id

        asyncio.create_task(
            self._run_conversation_flow(
                conversation_state, host_agent, guest_agent, callback
            )
        )

        return conversation_id

    async def _run_conversation_flow(
        self,
        conversation_state: ConversationState,
        host_agent: PodcastHostAgent,
        guest_agent: PodcastGuestAgent,
        callback: Optional[Callable] = None
    ) -> None:
        """Run conversation flow with Llama agents."""

        conversation_id = conversation_state.conversation_id

        try:
            if callback:
                await self._safe_callback(
                    callback,
                    {
                        "type": "conversation_started",
                        "conversation_id": conversation_id,
                        "timestamp": format_timestamp()
                    }
                )

            # Host introduction
            await self._notify_callback(callback, {
                "type": "status",
                "message": "Host is preparing introduction...",
                "conversation_id": conversation_id
            })

            host_intro = await host_agent.generate_introduction(
                topic=conversation_state.context,
                guest_name="our expert guest"
            )

            if host_intro:
                conversation_state.add_message("Host", host_intro)
                await self._notify_callback(callback, {
                    "type": "message",
                    "speaker": "Host",
                    "content": host_intro,
                    "timestamp": format_timestamp()
                })

            # Guest response to introduction
            await self._notify_callback(callback, {
                "type": "status", 
                "message": "Guest is responding to introduction...",
                "conversation_id": conversation_id
            })

            guest_intro_response = await guest_agent.respond_to_introduction(
                host_introduction=host_intro,
                topic=conversation_state.context
            )

            if guest_intro_response:
                conversation_state.add_message("Guest", guest_intro_response)
                await self._notify_callback(callback, {
                    "type": "message",
                    "speaker": "Guest", 
                    "content": guest_intro_response,
                    "timestamp": format_timestamp()
                })

            # Main conversation loop
            for turn in range(8):
                if not conversation_state.is_active:
                    break

                # Host's turn
                await self._notify_callback(callback, {
                    "type": "status",
                    "message": "Host is thinking...",
                    "conversation_id": conversation_id
                })

                host_response = await host_agent.respond_to_guest(
                    conversation_history=conversation_state.messages,
                    topic=conversation_state.context
                )

                if host_response:
                    conversation_state.add_message("Host", host_response)
                    await self._notify_callback(callback, {
                        "type": "message",
                        "speaker": "Host",
                        "content": host_response,
                        "timestamp": format_timestamp(),
                        "turn": turn * 2 + 3
                    })

                await asyncio.sleep(2)

                # Guest's turn
                await self._notify_callback(callback, {
                    "type": "status",
                    "message": "Guest is formulating response...",
                    "conversation_id": conversation_id
                })

                guest_response = await guest_agent.respond_to_host(
                    conversation_history=conversation_state.messages,
                    topic=conversation_state.context
                )

                if guest_response:
                    conversation_state.add_message("Guest", guest_response)
                    await self._notify_callback(callback, {
                        "type": "message",
                        "speaker": "Guest",
                        "content": guest_response,
                        "timestamp": format_timestamp(),
                        "turn": turn * 2 + 4
                    })

                if self._should_end_conversation(guest_response, turn):
                    break

                await asyncio.sleep(2)

            # Host closing
            await self._notify_callback(callback, {
                "type": "status",
                "message": "Host is preparing closing remarks...",
                "conversation_id": conversation_id
            })

            host_closing = await host_agent.generate_closing(
                conversation_history=conversation_state.messages,
                topic=conversation_state.context
            )

            if host_closing:
                conversation_state.add_message("Host", host_closing)
                await self._notify_callback(callback, {
                    "type": "message",
                    "speaker": "Host",
                    "content": host_closing,
                    "timestamp": format_timestamp()
                })

            conversation_state.is_active = False

            await self._notify_callback(callback, {
                "type": "conversation_ended",
                "conversation_id": conversation_id,
                "summary": conversation_state.get_conversation_summary(),
                "timestamp": format_timestamp()
            })

        except Exception as e:
            logger.error(
                "Error in conversation flow",
                conversation_id=conversation_id,
                error=str(e)
            )

            conversation_state.is_active = False

            await self._notify_callback(callback, {
                "type": "conversation_error",
                "conversation_id": conversation_id,
                "error": str(e),
                "timestamp": format_timestamp()
            })

    def _should_end_conversation(self, response: str, turn: int) -> bool:
        """Determine if conversation should end naturally."""
        if turn >= 6:
            end_signals = [
                "thank you",
                "great discussion",
                "wrap up",
                "final thoughts",
                "closing",
                "appreciate",
                "wonderful conversation"
            ]

            response_lower = response.lower()
            return any(signal in response_lower for signal in end_signals)

        return False

    async def _notify_callback(self, callback: Optional[Callable], data: Dict[str, Any]) -> None:
        """Safely notify callback."""
        if callback:
            await self._safe_callback(callback, data)

    async def _safe_callback(self, callback: Callable, data: Dict[str, Any]) -> None:
        """Safely execute callback."""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(data)
            else:
                callback(data)
        except Exception as e:
            logger.error("Error in conversation callback", error=str(e))

    def get_stats(self) -> Dict[str, Any]:
        """Get conversation manager statistics."""
        return {
            "active_sessions": len(self.active_sessions),
            "sessions": list(self.active_sessions.keys())
        }


# Global conversation manager instance
conversation_manager = ConversationManager()
