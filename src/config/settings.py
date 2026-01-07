"""Configuration management for the Agentic AI system."""

from pathlib import Path
from typing import Literal, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # API Keys
    anthropic_api_key: str
    openai_api_key: Optional[str] = None

    # Model Configuration
    anthropic_model: str = "claude-sonnet-4-5-20250929"
    temperature: float = 0.7
    max_tokens: int = 4096

    # Project Configuration
    project_name: str = "agentic-ai-tp"
    log_level: str = "INFO"

    # Memory Configuration
    memory_type: Literal["local", "redis", "chromadb"] = "local"
    memory_path: Path = Path("./data/memory")

    # Agent Configuration
    max_iterations: int = 10
    timeout_seconds: int = 300

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure memory path exists
        self.memory_path.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
