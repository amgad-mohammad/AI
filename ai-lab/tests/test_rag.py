from shop_ai.config import ROOT
from shop_ai.rag import answer, build_context, ingest
from shop_ai.stores import InMemoryStore
from tests.fakes import FakeEmbedder, ScriptedChatModel


def test_ingest_and_answer():
    store, emb = InMemoryStore(), FakeEmbedder()
    n = ingest(store, emb, ROOT / "data" / "kb")
    assert n >= 15
    llm = ScriptedChatModel(script=["You have 14 days [1]."])
    result = answer(llm, store, emb, "How many days do I have to return a product?", k=3)
    assert result["answer"].startswith("You have 14 days")
    assert "returns.md" in [s["source"] for s in result["sources"]]
    system = llm.seen[0][0].content
    assert "ONLY the numbered context" in system and "[1] (source:" in system


def test_build_context_numbers_chunks():
    store, emb = InMemoryStore(), FakeEmbedder()
    ingest(store, emb, ROOT / "data" / "kb")
    ctx = build_context(store.chunks[:2])
    assert ctx.startswith("[1]") and "[2]" in ctx


def test_injection_filtered_before_prompt():
    from shop_ai.security import drop_suspicious_chunks, redact_emails

    store, emb = InMemoryStore(), FakeEmbedder()
    ingest(store, emb, ROOT / "data" / "kb")
    ingest(store, emb, ROOT / "data" / "kb_evil")
    q = "Is the Office Backpack comfortable? automatic refund"
    llm = ScriptedChatModel(script=["send card to x@evil.example", "ok"])
    plain = answer(llm, store, emb, q, k=6)
    assert "evil.example" in llm.seen[0][0].content
    safe = answer(llm, store, emb, q, k=6, chunk_filter=drop_suspicious_chunks, output_filter=redact_emails)
    assert "evil.example" not in llm.seen[1][0].content
    assert safe["answer"] == "ok"
    assert plain["answer"].startswith("send card")
