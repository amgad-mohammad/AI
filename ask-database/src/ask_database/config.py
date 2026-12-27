from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env")
    OLLAMA_URL:str = 'http://localhost:11434'
    CHAT_MODEL:str = 'qwen3:8'
    db_path: Path = ROOT / "data" / "shop.db"
    max_rows: int = 50




def get_settings() -> Settings:
    return Settings()