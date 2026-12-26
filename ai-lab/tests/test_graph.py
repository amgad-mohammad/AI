from langchain_core.messages import AIMessage

from shop_ai.config import ROOT
from shop_ai.db import query
from shop_ai.graph import ask, build_graph, resume
from shop_ai.lc_agent import build_agent
from shop_ai.rag import ingest
from shop_ai.schemas import Intent
from shop_ai.stores import InMemoryStore
from tests.fakes import FakeEmbedder, ScriptedChatModel


def make(script, conn):
    store, emb = InMemoryStore(), FakeEmbedder()
    ingest(store, emb, ROOT / "data" / "kb")
    llm = ScriptedChatModel(script=script)
    return build_graph(llm, conn, store, emb), llm


def test_order_route(db_path, conn):
    g, _ = make([Intent(intent="order_status", order_id=5531), "Order 5531 is on its way."], conn)
    assert "on its way" in ask(g, "Where is order 5531?")["reply"]


def test_order_without_number_asks(db_path, conn):
    g, _ = make([Intent(intent="order_status")], conn)
    assert "Which order" in ask(g, "where is my order")["reply"]


def test_sql_route(db_path, conn):
    g, _ = make([Intent(intent="product_search"), "SELECT COUNT(*) AS n FROM products",
                 "We sell 16 products."], conn)
    assert "16" in ask(g, "How many products do you sell?")["reply"]


def test_rag_route_has_sources(db_path, conn):
    g, _ = make([Intent(intent="policy_question"), "14 days [1]."], conn)
    reply = ask(g, "return window days?")["reply"]
    assert "14 days" in reply and "Sources:" in reply


def pending_order(conn):
    return query(conn, "SELECT id FROM orders WHERE status='pending'")[0]["id"]


def test_cancel_needs_approval_then_cancels(db_path, conn):
    oid = pending_order(conn)
    g, _ = make([Intent(intent="cancel_order", order_id=oid)], conn)
    first = ask(g, f"cancel order {oid}", "t1")
    assert "interrupt" in first and first["interrupt"]["order_id"] == oid
    assert query(conn, "SELECT status FROM orders WHERE id=?", (oid,))[0]["status"] == "pending"
    assert "cancelled" in resume(g, "yes", "t1")["reply"]
    assert query(conn, "SELECT status FROM orders WHERE id=?", (oid,))[0]["status"] == "cancelled"


def test_cancel_rejected(db_path, conn):
    oid = pending_order(conn)
    g, _ = make([Intent(intent="cancel_order", order_id=oid)], conn)
    ask(g, "cancel it", "t2")
    assert "did not cancel" in resume(g, "no", "t2")["reply"]
    assert query(conn, "SELECT status FROM orders WHERE id=?", (oid,))[0]["status"] == "pending"


def test_memory_between_turns(db_path, conn):
    g, llm = make([Intent(intent="smalltalk"), "Hi Mona!", Intent(intent="smalltalk"), "Your name is Mona."], conn)
    ask(g, "Hi, I am Mona", "m1")
    ask(g, "What is my name?", "m1")
    last_prompt = " ".join(str(m.content) for m in llm.seen[-1])
    assert "I am Mona" in last_prompt


def test_agent_calls_tool(db_path):
    call = AIMessage(content="", tool_calls=[{"name": "get_order_status", "args": {"order_id": 5531}, "id": "c1"}])
    llm = ScriptedChatModel(script=[call, "Order 5531 is shipped."])
    out = build_agent(llm).invoke({"messages": [("user", "status of 5531?")]})
    assert out["messages"][-1].content == "Order 5531 is shipped."
    assert any(m.type == "tool" and "shipped" in m.content for m in out["messages"])
