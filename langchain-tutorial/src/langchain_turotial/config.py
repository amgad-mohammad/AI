from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # project folder (the file is in src/<package>/)

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env")

    MODEL_PROVIDER: str = "OLLAMA"
    CHAT_MODEL: str = "qwen3:8b"


def get_settings() -> Settings:
    return Settings()