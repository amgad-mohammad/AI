"""FastAPI app. Thin on purpose: HTTP in -> call our code -> HTTP out (Chapters 4 and 18)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from shop_ai import observability
from shop_ai.graph import ask, build_graph, resume


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    thread_id: str = "default"


class PromptIn(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)


class ResumeIn(BaseModel):
    decision: str
    thread_id: str = "default"


def default_graph():
    """Build the real graph from settings. Only called at startup, never in tests."""
    from shop_ai.config import get_settings
    from shop_ai.db import connect
    from shop_ai.llm import get_chat_model, get_embedder
    from shop_ai.wiring import make_store

    s, embedder = get_settings(), get_embedder()
    return build_graph(get_chat_model(), connect(s.db_path), make_store(s, embedder), embedder)


def create_app(graph=None, raw=None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.graph = graph or default_graph()
        app.state.raw = raw
        yield
        observability.flush()

    app = FastAPI(title="Shop AI", version="0.1.0", lifespan=lifespan)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/chat")
    def chat(body: ChatIn):
        with observability.trace_scope(session_id=body.thread_id):
            return ask(app.state.graph, body.message, body.thread_id, observability.run_config())

    @app.post("/llm/stream")
    def llm_stream(body: PromptIn):
        """Stream the model's words as they are produced (plain text)."""
        from shop_ai.raw import RawChat

        chat = app.state.raw or RawChat()
        messages = [{"role": "user", "content": body.prompt}]
        return StreamingResponse(chat.stream(messages), media_type="text/plain; charset=utf-8")

    @app.post("/chat/resume")
    def chat_resume(body: ResumeIn):
        if body.decision.lower() not in {"yes", "no"}:
            raise HTTPException(422, "decision must be 'yes' or 'no'")
        with observability.trace_scope(session_id=body.thread_id):
            return resume(app.state.graph, body.decision, body.thread_id, observability.run_config())

    return app
