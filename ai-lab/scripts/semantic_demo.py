"""A SIMPLE semantic search demo on the 16 shop products.   Run: uv run python scripts/semantic_demo.py

What it does, step by step (read the printed output):
  1. creates a Solr collection "products_semantic"
  2. defines its fields:  name (text), description (text), vector (numbers)
  3. reads the products from SQLite and turns each one into a vector with Ollama
  4. sends the documents to Solr
  5. asks questions in plain words and compares KEYWORD search with MEANING search
"""

import httpx

from shop_ai.config import get_settings
from shop_ai.db import connect, query
from shop_ai.llm import get_embedder

NAME = "products_semantic"


def create_collection(http: httpx.Client, base: str) -> None:
    """Create the collection if it does not exist (SolrCloud, the Docker default)."""
    have = http.get(f"{base}/admin/collections", params={"action": "LIST"}).json()["collections"]
    if NAME in have:
        print(f"1. collection {NAME} already exists")
        return
    http.get(f"{base}/admin/collections", params={
        "action": "CREATE", "name": NAME, "numShards": 1, "replicationFactor": 1}).raise_for_status()
    print(f"1. created collection {NAME}")


def define_fields(http: httpx.Client, base: str, dim: int) -> None:
    """The schema: one text field for the words, one vector field for the numbers."""
    url = f"{base}/{NAME}/schema"
    types = {t["name"] for t in http.get(f"{url}/fieldtypes").json()["fieldTypes"]}
    if "products_vector" not in types:
        http.post(url, json={"add-field-type": {
            "name": "products_vector", "class": "solr.DenseVectorField",
            "vectorDimension": dim, "similarityFunction": "cosine"}}).raise_for_status()
    have = {f["name"] for f in http.get(f"{url}/fields").json()["fields"]}
    for field in [{"name": "name", "type": "text_general", "stored": True},
                  {"name": "description", "type": "text_general", "stored": True},
                  {"name": "vector", "type": "products_vector", "indexed": True, "stored": True}]:
        if field["name"] not in have:
            http.post(url, json={"add-field": field}).raise_for_status()
    print(f"2. fields: name (text), description (text), vector ({dim} numbers)")


def index_products(http: httpx.Client, base: str, products: list[dict], vectors: list[list[float]]) -> None:
    docs = [{"id": str(p["id"]), "name": p["name"], "description": p["description"], "vector": v}
            for p, v in zip(products, vectors, strict=True)]
    http.post(f"{base}/{NAME}/update", params={"commit": "true"}, json=docs).raise_for_status()
    print(f"4. sent {len(docs)} documents to Solr")


def first(value):
    return value[0] if isinstance(value, list) else value


def keyword_search(http: httpx.Client, base: str, text: str, k: int = 3) -> list[str]:
    body = {"query": text, "limit": k, "fields": "name",
            "params": {"defType": "edismax", "qf": "name^3 description", "q.op": "OR"}}
    docs = http.post(f"{base}/{NAME}/query", json=body).json()["response"]["docs"]
    return [first(d["name"]) for d in docs]


def meaning_search(http: httpx.Client, base: str, vector: list[float], k: int = 3) -> list[tuple[str, float]]:
    body = {"query": f"{{!knn f=vector topK={k}}}{vector}", "limit": k, "fields": "name,score"}
    docs = http.post(f"{base}/{NAME}/query", json=body).json()["response"]["docs"]
    return [(first(d["name"]), d["score"]) for d in docs]


if __name__ == "__main__":
    s = get_settings()
    embedder = get_embedder()
    with httpx.Client(timeout=60) as http:
        create_collection(http, s.solr_url)

        products = query(connect(s.db_path), "SELECT id, name, description FROM products")
        texts = [f"{p['name']}. {p['description']}" for p in products]  # ONE short text per product
        vectors = embedder.embed_documents(texts)
        define_fields(http, s.solr_url, len(vectors[0]))
        print(f"3. product 1 text   : {texts[0][:70]}...")
        print(f"   product 1 vector : {[round(x, 3) for x in vectors[0][:5]]} ... ({len(vectors[0])} numbers)")
        index_products(http, s.solr_url, products, vectors)

        print("\n5. Questions (keyword search vs meaning search)")
        for question in ["something to carry my laptop on the bus",
                         "protect my computer from scratches",
                         "backpak",
                         "hear music without noise around me"]:
            print(f"\n   Q: {question}")
            print("   keyword :", keyword_search(http, s.solr_url, question) or "nothing found")
            hits = meaning_search(http, s.solr_url, embedder.embed_query(question))
            print("   meaning :", [f"{n} ({sc:.2f})" for n, sc in hits])