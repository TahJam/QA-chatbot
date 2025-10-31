"""Configuration and environment variables for the FastAPI application."""
from dotenv import load_dotenv
import os
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Configuration
    llm_model: str = os.getenv("LLM_MODEL", "google_genai:gemini-2.5-flash-lite")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")

    # FastAPI Configuration
    fastapi_host: str = os.getenv("FASTAPI_HOST", "0.0.0.0")
    fastapi_port: int = int(os.getenv("FASTAPI_PORT", "8000"))
    fastapi_debug: bool = os.getenv("FASTAPI_DEBUG", "False").lower() == "true"

    # Session Configuration
    session_timeout_minutes: int = int(os.getenv("SESSION_TIMEOUT_MINUTES", "60"))
    session_cleanup_interval_minutes: int = int(os.getenv("SESSION_CLEANUP_INTERVAL_MINUTES", "5"))

    # Document Processing
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1000"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    retriever_k: int = int(os.getenv("RETRIEVER_K", "2"))

    # CORS Configuration
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:3000")

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = 'ignore'


settings = Settings()
