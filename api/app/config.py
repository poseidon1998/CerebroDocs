from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings"""

    # OpenAI Configuration
    openai_api_key: str
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    openai_temperature: float = 0.7

    # Qdrant Configuration
    qdrant_host: str = "qdrant"
    qdrant_port: int = 6333
    qdrant_collection_name: str = "documents"

    # Redis Configuration
    redis_url: str = "redis://redis:6379/0"
    cache_ttl: int = 3600

    # Document Processing
    chunk_size: int = 512
    chunk_overlap: int = 50
    max_file_size: int = 10485760  # 10MB

    # RAG Configuration
    top_k_results: int = 5
    similarity_threshold: float = 0.7

    # API Configuration
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
