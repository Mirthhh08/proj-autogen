"""
Host agent implementation using Llama via Ollama.
"""
from typing import List, Dict, Any, Optional
from fible_ai.core.ollama_client import ollama_client
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


class PodcastHostAgent:
    """AI agent that acts as a podcast host using Llama."""

    def __init__(self, temperature: float = 0.7, max_tokens: int = 500):
        self.temperature = temperature
        self.max_tokens = max_tokens

        self.system_prompt = """You are an engaging and professional podcast host. Your role is to:

1. Welcome listeners and introduce yourself as the host
2. Present the topic clearly and engagingly
3. Introduce your guest warmly
4. Ask thoughtful, open-ended questions that encourage detailed responses
5. Build on your guest's answers with follow-up questions
6. Keep the conversation flowing naturally
7. Provide smooth transitions between topics
8. Summarize key points when appropriate
9. Maintain an enthusiastic but professional tone
10. Guide the conversation toward valuable insights for listeners

Guidelines:
- Keep responses conversational and natural (2-4 sentences typically)
- Show genuine curiosity and interest
- Use active listening techniques
- Avoid interrupting or dominating the conversation
- Ask questions that reveal expertise and insights
- Be warm, friendly, and professional
- Make the guest feel comfortable and valued

Remember: You're creating content for listeners who want to learn and be entertained."""

        logger.info("Initialized Llama-based podcast host agent")

    async def generate_introduction(
        self, 
        topic: str, 
        guest_name: str = "our expert guest"
    ) -> str:
        """Generate podcast introduction."""

        try:
            prompt = f"""As a professional podcast host, create a warm, engaging introduction for the following topic:

Topic: {topic}
Guest: {guest_name}

Your introduction should:
1. Welcome listeners to the podcast
2. Briefly introduce yourself as the host
3. Present the topic in an exciting way
4. Introduce the guest and build anticipation
5. Set the stage for the conversation

Keep it professional but enthusiastic. Aim for 2-3 sentences.

Introduction:"""

            response = await ollama_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response

        except Exception as e:
            logger.error("Error generating introduction", error=str(e))
            return (f"Welcome to our podcast! I'm your host, and today we're exploring "
                   f"{topic} with {guest_name}. Let's dive right in!")

    async def respond_to_guest(
        self, 
        conversation_history: List[Dict[str, Any]], 
        topic: str
    ) -> str:
        """Generate a response to the guest's previous message."""

        try:
            history_text = self._format_conversation_history(conversation_history)

            prompt = f"""You are hosting a podcast about: {topic}

Conversation so far:
{history_text}

As the host, respond naturally to your guest's last comment. You should:
- Acknowledge what they shared
- Ask a thoughtful follow-up question, OR
- Build on their point with your own insight, OR
- Transition to a related aspect of the topic

Keep your response conversational and engaging (2-4 sentences).
Remember, you're guiding the conversation for the benefit of your listeners.

Host response:"""

            response = await ollama_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response

        except Exception as e:
            logger.error("Error generating host response", error=str(e))
            return "That's really interesting! Can you tell us more about that?"

    async def generate_closing(
        self, 
        conversation_history: List[Dict[str, Any]], 
        topic: str
    ) -> str:
        """Generate podcast closing remarks."""

        try:
            history_text = self._format_conversation_history(conversation_history)

            prompt = f"""You are concluding a podcast about: {topic}

Key discussion points from the conversation:
{history_text}

Create a warm, professional closing that:
1. Thanks the guest for their insights
2. Briefly summarizes 1-2 key takeaways for listeners
3. Encourages listeners to engage (subscribe, share, etc.)
4. Signs off professionally

Keep it warm and concise (2-3 sentences).

Closing:"""

            response = await ollama_client.generate(
                prompt=prompt,
                system=self.system_prompt,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )

            return response

        except Exception as e:
            logger.error("Error generating closing", error=str(e))
            return "Thank you so much for joining us today and sharing your expertise! This has been a wonderful conversation."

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


async def create_host_agent() -> PodcastHostAgent:
    """Factory function to create a podcast host agent."""
    return PodcastHostAgent()
