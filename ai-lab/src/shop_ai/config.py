"""All settings live here. Values come from environment variables or the .env file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator

ROOT = Path(__file__).resolve().parents[2]  # the ai-lab folder


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    # Which provider answers chat requests.
    llm_provider: Literal["ollama", "groq"] = "ollama"

    # Ollama (local)
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "qwen3:8b"
    ollama_embed_model: str = "qwen3-embedding:0.6b"
    ollama_num_ctx: int = 8192
    ollama_reasoning: bool | None = False

    # Groq (cloud)
    groq_api_key: str = ""
    groq_chat_model: str = "openai/gpt-oss-20b"

    # Data
    db_path: Path = ROOT / "data" / "shop.db"
    solr_url: str = "http://localhost:8983/solr"
    rag_backend: Literal["memory", "solr"] = "memory"  # where RAG chunks live
    solr_core: str = "shop_kb"
    embed_dim: int = 1024  # must match the embedding model (qwen3-embedding:0.6b = 1024)
    @field_validator("db_path")
    @classmethod
    def _db_path_from_project_root(cls, v: Path) -> Path:
        """A relative DB_PATH means 'relative to the ai-lab folder', whatever folder you run from."""
        return v if v.is_absolute() else ROOT / v


@lru_cache
def get_settings() -> Settings:
    """Create the settings once and reuse them."""
    return Settings()
