"""Core configuration management using pydantic-settings."""
import os
from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    openai_api_key: str
    google_maps_api_key: str
    openweather_api_key: str
    admin_key: str = "default-admin-key-change-in-production"

    # Model Configuration
    model_name: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # RAG Configuration
    chunk_size: int = 800
    chunk_overlap: int = 100
    max_retrieved_docs: int = 5

    # Paths
    vectorstore_path: str = str(Path("data/vectorstore"))
    knowledge_base_path: str = str(Path("data/knowledge_base"))
    log_level: str = "INFO"

    # CORS Configuration
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000", "*"]

    # Application
    api_title: str = "TunisAI - Smart Tunisia Travel Companion"
    api_version: str = "1.0.0"

    class Config:
        """Settings configuration."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Create global settings instance
settings = Settings()  # type: ignore
