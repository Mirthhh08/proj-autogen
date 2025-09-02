"""
Ollama client for local Llama model inference.
"""
import asyncio
import httpx
from typing import Dict, Any, Optional, List
from fible_ai.config import settings
from fible_ai.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaClient:
    """Client for interacting with Ollama API."""

    def __init__(self, base_url: str = None, model: str = None):
        self.base_url = base_url or settings.ollama_host
        self.model = model or settings.ollama_model
        self.client = httpx.AsyncClient(timeout=60.0)

    async def generate(
        self, 
        prompt: str, 
        system: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Generate text using Ollama."""

        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "system": system,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }

            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                logger.error(f"Ollama API error: {response.status_code} - {response.text}")
                return "I apologize, but I'm having trouble generating a response right now."

        except Exception as e:
            logger.error(f"Error calling Ollama: {str(e)}")
            return "I'm experiencing technical difficulties. Please try again."

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """Chat completion using Ollama."""

        try:
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }

            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("message", {}).get("content", "").strip()
            else:
                logger.error(f"Ollama chat API error: {response.status_code}")
                return "I apologize, but I'm having trouble responding right now."

        except Exception as e:
            logger.error(f"Error in Ollama chat: {str(e)}")
            return "I'm experiencing technical difficulties. Please try again."

    async def is_available(self) -> bool:
        """Check if Ollama is available."""
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except:
            return False

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()


# Global Ollama client instance
ollama_client = OllamaClient()
