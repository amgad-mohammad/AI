from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # the final-project folder
DB_PATH = ROOT / "data" / "shop.db"             # shop data (read-only)
CHATS_DB_PATH = ROOT / "data" / "chats.db"      # saved conversations

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    MODEL_PROVIDER: str = "OLLAMA"
    CHAT_MODEL: str = "qwen3:8b"
    OLLAMA_URL: str = "http://localhost:11434"
    EMBEDDING_MODEL: str = "qwen3-embedding:0.6b"


def get_settings() -> Settings:
    return Settings()