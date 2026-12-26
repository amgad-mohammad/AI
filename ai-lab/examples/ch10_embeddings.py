"""Chapter 10: semantic search from scratch, no database."""

from shop_ai.config import ROOT
from shop_ai.llm import get_embedder
from shop_ai.rag import ingest
from shop_ai.stores import InMemoryStore

emb, store = get_embedder(), InMemoryStore()
print("chunks indexed:", ingest(store, emb, ROOT / "data" / "kb"))
v = emb.embed_query("hello")
print("one vector has", len(v), "numbers, first three:", [round(x, 3) for x in v[:3]])

for q in ["Can I send back a gift?", "how do I carry my laptop?", "الشحن بكام؟"]:
    print(f"\nQ: {q}")
    for chunk, score in store.vector_search(emb.embed_query(q), k=3):
        print(f"  {score:.2f}  {chunk.source:18s} {chunk.title}")
