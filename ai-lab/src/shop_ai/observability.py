"""Langfuse tracing, switched on only when keys exist in .env (Chapter 17)."""

import os
from contextlib import contextmanager

from dotenv import load_dotenv

from shop_ai.config import ROOT


def langfuse_enabled() -> bool:
    load_dotenv(ROOT / ".env")  # the Langfuse SDK reads os.environ, not our Settings class
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


def callbacks() -> list:
    """LangChain/LangGraph callbacks. Empty list = no tracing."""
    if not langfuse_enabled():
        return []
    from langfuse.langchain import CallbackHandler

    return [CallbackHandler()]


@contextmanager
def trace_scope(*, session_id: str, user_id: str | None = None, tags: list[str] | None = None):
    """Everything inside this block is grouped into one session (= one conversation) in Langfuse."""
    if not langfuse_enabled():
        yield
        return
    from langfuse import propagate_attributes

    with propagate_attributes(session_id=session_id, user_id=user_id, tags=tags or []):
        yield


def run_config() -> dict:
    """Pass this as `config=` to graph.invoke / ask / resume."""
    return {"callbacks": callbacks()}


def flush() -> None:
    """Call before a short script exits, otherwise the last traces may be lost."""
    if langfuse_enabled():
        from langfuse import get_client

        get_client().flush()


def score(trace_id: str, name: str, value: float, comment: str = "") -> None:
    """Attach a number to a trace (for example 1 = good answer, 0 = bad)."""
    if langfuse_enabled():
        from langfuse import get_client

        get_client().create_score(trace_id=trace_id, name=name, value=value, comment=comment or None)
