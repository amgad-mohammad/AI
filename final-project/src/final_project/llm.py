from langchain_ollama import ChatOllama
from config import get_settings


def get_llm()-> ChatOllama:
    s=get_settings()
    if s.MODEL_PROVIDER == "OLLAMA":
        llm= ChatOllama(model=s.CHAT_MODEL,reasoning=False)
        return llm
    raise ValueError(f"Unknown MODEL_PROVIDER: {s.MODEL_PROVIDER}")