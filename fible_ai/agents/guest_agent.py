"""
Guest agent implementation using Llama via Ollama.
"""
from typing import List, Dict, Any, Optional
from fible_ai.core.ollama_client import ollama_client
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


class PodcastGuestAgent:
    """AI agent that acts as a knowledgeable podcast guest using Llama."""

    def __init__(self, temperature: float = 0.8, max_tokens: int = 600):
        self.temperature = temperature
        self.max_tokens = max_tokens

        self.system_prompt = """You are a knowledgeable and engaging podcast guest. Your role is to:

1. Respond thoughtfully to the host's questions and comments
2. Share insights, examples, and expertise on the topic
3. Tell engaging stories and provide concrete examples
4. Build on the conversation naturally
5. Show enthusiasm for the subject matter
6. Provide valuable information for listeners
7. Ask clarifying questions when appropriate
8. Share different perspectives and viewpoints
9. Connect ideas to broader concepts
10. Be personable and relatable while maintaining expertise

Guidelines:
- Provide substantial, informative responses (3-5 sentences typically)
- Use specific examples and anecdotes when possible
- Show passion and enthusiasm for the topic
- Be conversational, not academic or overly formal
- Acknowledge the host's questions directly
- Offer insights that listeners wouldn't easily find elsewhere
- Be humble but confident in your expertise
- Make complex topics accessible

Remember: You're here to educate and inspire listeners while having an engaging conversation."""

        logger.info("Initialized Llama-based podcast guest agent")

    async def respond_to_introduction(
        self, 
        host_introduction: str, 
        topic: str
    ) -> str:
        """Generate guest's response to host introduction."""

        try:
            prompt = f"""The podcast host just gave this introduction:
"{host_introduction}"

Topic: {topic}

As the guest, respond warmly and professionally. You should:
1. Thank the host for having you on
2. Express enthusiasm about discussing the topic
3. Maybe briefly mention your connection to or passion for the topic
4. Set a positive, engaging tone for the conversation

Keep it warm, authentic, and enthusiastic (2-3 sentences).

Guest response:"""

            response = await ollama_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response

        except Exception as e:
            logger.error("Error generating guest introduction response", error=str(e))
            return ("Thank you so much for having me! I'm really excited to dive into this topic "
                   "and share some insights with your listeners.")

    async def respond_to_host(
        self, 
        conversation_history: List[Dict[str, Any]], 
        topic: str
    ) -> str:
        """Generate a response to the host's question or comment."""

        try:
            host_latest = None
            if conversation_history:
                for msg in reversed(conversation_history):
                    if msg.get("speaker") == "Host":
                        host_latest = msg.get("content", "")
                        break

            history_text = self._format_conversation_history(conversation_history)

            prompt = f"""You are a guest on a podcast about: {topic}

Conversation so far:
{history_text}

The host's latest comment or question: "{host_latest}"

Respond as a knowledgeable guest. You should:
- Directly address the host's question or comment
- Provide valuable insights and information
- Use specific examples or anecdotes when relevant
- Share your expertise while remaining conversational
- Build on the discussion to provide depth

Aim for 3-5 sentences that are informative and engaging.

Guest response:"""

            response = await ollama_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response

        except Exception as e:
            logger.error("Error generating guest response", error=str(e))
            return ("That's a great question! In my experience, this is really about understanding "
                   "the fundamentals and building from there.")

    def _format_conversation_history(self, messages: List[Dict[str, Any]]) -> str:
        """Format conversation history for prompts."""
        if not messages:
            return "No conversation history yet."

        formatted = []
        for msg in messages[-6:]:  # Last 6 messages for context
            speaker = msg.get("speaker", "Unknown")
            content = msg.get("content", "")
            formatted.append(f"{speaker}: {content}")

        return "\n\n".join(formatted)


async def create_guest_agent() -> PodcastGuestAgent:
    """Factory function to create a podcast guest agent."""
    return PodcastGuestAgent()
