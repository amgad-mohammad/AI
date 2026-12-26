"""Create the Solr core and schema, then index the knowledge base.   Run: uv run python scripts/solr_setup.py"""

from shop_ai.chunking import load_folder
from shop_ai.config import ROOT, get_settings
from shop_ai.llm import get_embedder
from shop_ai.solr import SolrClient

CORE = "shop_kb"

if __name__ == "__main__":
    s = get_settings()
    solr = SolrClient(s.solr_url, CORE, s.embed_dim)
    if not solr.core_exists():
        solr.create_core()
        print(f"created core {CORE}")
    solr.ensure_schema()
    chunks = load_folder(ROOT / "data" / "kb")
    vectors = get_embedder().embed_documents([c.text for c in chunks])
    assert len(vectors[0]) == s.embed_dim, f"embedding has {len(vectors[0])} dims, EMBED_DIM is {s.embed_dim}"
    solr.delete_all()
    solr.add(chunks, vectors)
    print(f"indexed {len(chunks)} chunks. Facets: {solr.facet_sources()}")
