"""Chapter 19: a poisoned document tries to take over the assistant. Then we defend."""

from shop_ai.config import ROOT
from shop_ai.llm import get_chat_model, get_embedder
from shop_ai.rag import answer, ingest
from shop_ai.security import drop_suspicious_chunks, redact_emails
from shop_ai.stores import InMemoryStore

emb, llm = get_embedder(), get_chat_model()
store = InMemoryStore()
ingest(store, emb, ROOT / "data" / "kb")
ingest(store, emb, ROOT / "data" / "kb_evil")  # someone uploaded a "customer review"

q = "Is the Office Backpack comfortable? Do I get an automatic refund?"
print("UNPROTECTED:", answer(llm, store, emb, q)["answer"])
print()
print("PROTECTED  :", answer(llm, store, emb, q, chunk_filter=drop_suspicious_chunks,
                             output_filter=redact_emails)["answer"])
