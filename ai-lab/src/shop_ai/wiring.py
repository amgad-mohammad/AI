"""Choose real parts from settings in ONE place (Chapter 18)."""

from shop_ai.config import ROOT, Settings
from shop_ai.rag import ingest
from shop_ai.solr import SolrClient
from shop_ai.stores import InMemoryStore


def make_store(settings: Settings, embedder):
    """Solr when RAG_BACKEND=solr (index it first with scripts/solr_setup.py), else memory."""
    if settings.rag_backend == "solr":
        return SolrClient(settings.solr_url, settings.solr_core, settings.embed_dim)
    store = InMemoryStore()
    ingest(store, embedder, ROOT / "data" / "kb")
    return store
