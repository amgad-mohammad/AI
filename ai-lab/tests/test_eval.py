from shop_ai.config import ROOT
from shop_ai.evaluation import load_cases, retrieval_hit_rate, sql_accuracy
from shop_ai.rag import ingest
from shop_ai.stores import InMemoryStore
from shop_ai.text2sql import TextToSQL
from tests.fakes import FakeEmbedder, ScriptedChatModel


def test_retrieval_eval_runs():
    store, emb = InMemoryStore(), FakeEmbedder()
    ingest(store, emb, ROOT / "data" / "kb")
    cases = [c for c in load_cases(ROOT / "eval" / "rag_cases.jsonl") if c["source"] != "ar_shipping.md"]
    rate = retrieval_hit_rate(store, emb, cases, k=3, mode="hybrid")
    assert rate >= 0.7, rate


def test_sql_eval(conn):
    cases = load_cases(ROOT / "eval" / "sql_cases.jsonl")
    llm = ScriptedChatModel(script=[c["golden_sql"] for c in cases[:2]] + ["SELECT 1 AS n"])
    assert abs(sql_accuracy(TextToSQL(llm, conn), conn, cases) - 2 / 3) < 1e-9
