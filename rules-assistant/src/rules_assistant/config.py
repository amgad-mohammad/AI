from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env")
    ollama_url: str = "http://localhost:11434"
    chat_model: str = "qwen3:8b"
    embed_model: str = "qwen3-embedding:0.6b"
    solr_url: str = "http://localhost:8983/solr"
    collection: str = "company_rules"
    embed_dim: int = 1024


def get_settings()->Settings:
    return Settings()