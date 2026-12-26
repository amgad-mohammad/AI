"""Chapter 13: full RAG. Add --solr to use Solr instead of memory."""

import sys

from shop_ai.config import ROOT, get_settings
from shop_ai.llm import get_chat_model, get_embedder
from shop_ai.rag import answer, ingest
from shop_ai.solr import SolrClient
from shop_ai.stores import InMemoryStore

s, emb = get_settings(), get_embedder()
if "--solr" in sys.argv:
    store = SolrClient(s.solr_url, "shop_kb", s.embed_dim)
else:
    store = InMemoryStore()
    ingest(store, emb, ROOT / "data" / "kb")

question = " ".join(a for a in sys.argv[1:] if not a.startswith("--")) or "Can I return opened headphones?"
result = answer(get_chat_model(), store, emb, question)
print(result["answer"])
for src in result["sources"]:
    print(f"  [{src['n']}] {src['source']} - {src['title']}")
