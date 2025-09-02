"""
Configuration settings for Fible.ai application with Llama support.
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Ollama Configuration
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"

    # FastAPI Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    reload: bool = True

    # Streamlit Configuration  
    streamlit_port: int = 8501

    # Application Settings
    app_name: str = "Fible.ai"
    app_version: str = "0.1.0"
    secret_key: str = "your-secret-key-change-this-in-production"

    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "json"

    # Agent Configuration
    max_conversation_turns: int = 10
    conversation_timeout: int = 300  # seconds

    # WebSocket Configuration
    ws_heartbeat_interval: int = 30
    max_ws_connections: int = 100

    @property
    def fastapi_kwargs(self) -> dict:
        """FastAPI application kwargs."""
        return {
            "title": self.app_name,
            "version": self.app_version,
            "debug": self.debug,
        }


# Global settings instance
settings = Settings()
