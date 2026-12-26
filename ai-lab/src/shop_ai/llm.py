"""One place that creates the chat model and the embedding model.

Every other file calls get_chat_model() and never cares if it is Ollama or Groq.
"""

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel

from shop_ai.config import Settings, get_settings


def get_chat_model(settings: Settings | None = None, *, temperature: float = 0.0) -> BaseChatModel:
    s = settings or get_settings()
    if s.llm_provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=s.groq_chat_model, api_key=s.groq_api_key or None,
                        temperature=temperature, max_retries=2)
    from langchain_ollama import ChatOllama

    return ChatOllama(model=s.ollama_chat_model, base_url=s.ollama_base_url,
                      temperature=temperature, num_ctx=s.ollama_num_ctx,
                      reasoning=s.ollama_reasoning)


def get_embedder(settings: Settings | None = None) -> Embeddings:
    """Embeddings always run on Ollama (Groq has no embeddings API)."""
    s = settings or get_settings()
    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(model=s.ollama_embed_model, base_url=s.ollama_base_url)
