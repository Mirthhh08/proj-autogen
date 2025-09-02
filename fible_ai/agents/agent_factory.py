"""
Factory for creating and managing podcast agents.
"""
from typing import Tuple
from fible_ai.agents.host_agent import PodcastHostAgent, create_host_agent
from fible_ai.agents.guest_agent import PodcastGuestAgent, create_guest_agent
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


class AgentFactory:
    """Factory for creating and managing podcast agents."""

    async def create_podcast_agents(self) -> Tuple[PodcastHostAgent, PodcastGuestAgent]:
        """Create a pair of podcast agents (host and guest)."""

        try:
            host_agent = await create_host_agent()
            guest_agent = await create_guest_agent()

            logger.info("Created podcast agent pair")
            return host_agent, guest_agent

        except Exception as e:
            logger.error("Error creating podcast agents", error=str(e))
            raise


# Global agent factory instance
agent_factory = AgentFactory()
