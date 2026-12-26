"""Compare keyword, vector and hybrid retrieval on eval/rag_cases.jsonl.

Run:  uv run python scripts/eval_rag.py            (in-memory store)
      uv run python scripts/eval_rag.py --solr     (Solr store, after solr_setup.py)
"""

import sys

from shop_ai.config import ROOT, get_settings
from shop_ai.evaluation import load_cases, retrieval_hit_rate
from shop_ai.llm import get_embedder
from shop_ai.rag import ingest
from shop_ai.solr import SolrClient
from shop_ai.stores import InMemoryStore

if __name__ == "__main__":
    s, emb = get_settings(), get_embedder()
    if "--solr" in sys.argv:
        store = SolrClient(s.solr_url, "shop_kb", s.embed_dim)
    else:
        store = InMemoryStore()
        ingest(store, emb, ROOT / "data" / "kb")
    cases = load_cases(ROOT / "eval" / "rag_cases.jsonl")
    for mode in ("keyword", "vector", "hybrid"):
        print(f"{mode:8s} hit@3 = {retrieval_hit_rate(store, emb, cases, k=3, mode=mode):.0%}")
