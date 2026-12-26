from fastapi.testclient import TestClient

from shop_ai.api.app import create_app
from shop_ai.config import ROOT
from shop_ai.db import query
from shop_ai.graph import build_graph
from shop_ai.rag import ingest
from shop_ai.schemas import Intent
from shop_ai.stores import InMemoryStore
from tests.fakes import FakeEmbedder, ScriptedChatModel


def client_with(script, conn):
    store, emb = InMemoryStore(), FakeEmbedder()
    ingest(store, emb, ROOT / "data" / "kb")
    graph = build_graph(ScriptedChatModel(script=script), conn, store, emb)
    return TestClient(create_app(graph))


def test_health(db_path, conn):
    with client_with([], conn) as c:
        assert c.get("/health").json() == {"status": "ok"}


def test_chat_and_validation(db_path, conn):
    with client_with([Intent(intent="smalltalk"), "Hello!"], conn) as c:
        assert c.post("/chat", json={"message": "hi"}).json() == {"reply": "Hello!"}
        assert c.post("/chat", json={"message": ""}).status_code == 422


def test_cancel_flow_over_http(db_path, conn):
    oid = query(conn, "SELECT id FROM orders WHERE status='pending'")[0]["id"]
    with client_with([Intent(intent="cancel_order", order_id=oid)], conn) as c:
        r = c.post("/chat", json={"message": f"cancel {oid}", "thread_id": "x"}).json()
        assert r["interrupt"]["order_id"] == oid
        assert c.post("/chat/resume", json={"decision": "maybe", "thread_id": "x"}).status_code == 422
        r = c.post("/chat/resume", json={"decision": "yes", "thread_id": "x"}).json()
        assert "cancelled" in r["reply"]


def test_streaming_endpoint(db_path, conn):
    import json

    import httpx

    from shop_ai.config import Settings
    from shop_ai.raw import RawChat

    lines = "\n".join(json.dumps({"message": {"content": t}}) for t in ["Hel", "lo ", "world"])
    raw = RawChat(Settings(llm_provider="ollama"), transport=httpx.MockTransport(lambda r: httpx.Response(200, text=lines)))
    store, emb = InMemoryStore(), FakeEmbedder()
    graph = build_graph(ScriptedChatModel(script=[]), conn, store, emb)
    with TestClient(create_app(graph, raw)) as c:
        r = c.post("/llm/stream", json={"prompt": "hi"})
        assert r.text == "Hello world"
