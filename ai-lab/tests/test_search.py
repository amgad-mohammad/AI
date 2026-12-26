import httpx

from shop_ai.chunking import chunk_markdown, load_folder
from shop_ai.config import ROOT
from shop_ai.solr import SolrClient
from shop_ai.stores import InMemoryStore, hybrid_search, rrf
from tests.fakes import FakeEmbedder


def test_chunks_keep_title():
    chunks = chunk_markdown("# A\n\n## Return window\nfourteen days\n\n## Refund\nfive days", "r.md")
    assert [c.title for c in chunks] == ["Return window", "Refund"]
    assert chunks[0].text.startswith("Return window")


def test_long_section_is_split():
    text = "## T\n" + "\n\n".join(["word " * 60] * 6)
    assert len(chunk_markdown(text, "x.md", max_chars=700)) > 1


def make_store():
    emb, store = FakeEmbedder(), InMemoryStore()
    chunks = load_folder(ROOT / "data" / "kb")
    store.add(chunks, emb.embed_documents([c.text for c in chunks]))
    return emb, store


def test_vector_search_finds_returns():
    emb, store = make_store()
    top = store.vector_search(emb.embed_query("how many days to return a product"), k=3)
    assert "returns.md" in [c.source for c, _ in top]


def test_keyword_search_finds_warranty():
    _, store = make_store()
    top = store.keyword_search("warranty on laptops", k=2)
    assert top[0][0].source == "warranty.md"


def test_rrf_prefers_items_in_both_lists():
    _, store = make_store()
    a, b, c = store.chunks[0], store.chunks[1], store.chunks[2]
    merged = rrf([[a, b], [c, b]])
    assert merged[0][0].id == b.id


def test_hybrid_returns_k():
    emb, store = make_store()
    hits = hybrid_search(store, "free shipping above what amount", emb.embed_query("free shipping"), k=3)
    assert len(hits) == 3


def fake_solr(requests: list):
    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        path = request.url.path
        if path.endswith("/schema/fields"):
            return httpx.Response(200, json={"fields": [{"name": "id"}]})
        if path.endswith("/schema/fieldtypes"):
            return httpx.Response(200, json={"fieldTypes": []})
        if path.endswith("/query"):
            return httpx.Response(200, json={"response": {"docs": [
                {"id": ["a#0"], "title": ["T"], "text": ["hello"], "source": ["a.md"], "score": 1.5}]}})
        return httpx.Response(200, json={})
    return httpx.MockTransport(handler)


def test_solr_schema_calls():
    reqs: list = []
    SolrClient("http://solr/solr", "kb", 4, transport=fake_solr(reqs)).ensure_schema()
    posts = [r.read().decode() for r in reqs if r.method == "POST"]
    assert any("DenseVectorField" in p and '"vectorDimension":4' in p.replace(" ", "") for p in posts)
    assert sum('"add-field"' in p for p in posts) == 4


def test_solr_vector_query_syntax():
    reqs: list = []
    client = SolrClient("http://solr/solr", "kb", 2, transport=fake_solr(reqs))
    hits = client.vector_search([0.1, 0.2], k=3)
    body = reqs[-1].read().decode()
    assert "{!knn f=vector topK=3}[0.1, 0.2]" in body
    assert hits[0][0].id == "a#0" and hits[0][0].text == "hello"


def test_solr_keyword_uses_edismax():
    reqs: list = []
    SolrClient("http://solr/solr", "kb", 2, transport=fake_solr(reqs)).keyword_search("warranty")
    assert "edismax" in reqs[-1].read().decode()


def test_solr_demo_payloads():
    import json

    from shop_ai.solr_demo import add_product_fields, search, to_docs

    seen = []

    def handler(req: httpx.Request):
        seen.append((req.url.path, json.loads(req.content) if req.content else None))
        if req.url.path.endswith("/schema/fields"):
            return httpx.Response(200, json={"fields": [{"name": "name"}]})
        return httpx.Response(200, json={"response": {"numFound": 0, "docs": []}})

    http = httpx.Client(transport=httpx.MockTransport(handler))
    add_product_fields(http, "http://s/solr", "p")
    added = [b["add-field"]["name"] for path, b in seen if b and "add-field" in b]
    assert added == ["category", "price", "description"]  # "name" already existed
    search(http, "http://s/solr", "p", "bag", category="Bags", max_price=500)
    body = seen[-1][1]
    assert body["filter"] == ['category:"Bags"', "price:[* TO 500]"]
    assert body["params"]["qf"] == "name^3 description"
    assert to_docs([{"id": 1, "name": "a", "category": "c", "price": 2.0, "description": "d"}])[0]["id"] == "1"
