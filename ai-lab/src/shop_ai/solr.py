"""A small Solr client built on httpx (Chapters 11-12).

We talk to Solr's HTTP API directly. No special library: you see exactly what is sent.
"""

import httpx

from shop_ai.chunking import Chunk
from shop_ai.stores import rrf

VECTOR_TYPE = "knn_vector"


class SolrClient:
    def __init__(self, base_url: str, core: str, dim: int, *,
                 transport: httpx.BaseTransport | None = None, timeout: float = 30.0):
        self.base_url, self.core, self.dim = base_url.rstrip("/"), core, dim
        self.http = httpx.Client(transport=transport, timeout=timeout)

    # ---- setup -------------------------------------------------------------
    def is_cloud(self) -> bool:
        """The official Docker image starts Solr in SolrCloud mode, where a 'core' is a COLLECTION."""
        r = self.http.get(f"{self.base_url}/admin/info/system")
        r.raise_for_status()
        return r.json().get("mode") == "solrcloud"

    def core_exists(self) -> bool:
        if self.is_cloud():
            r = self.http.get(f"{self.base_url}/admin/collections", params={"action": "LIST"})
            r.raise_for_status()
            return self.core in r.json().get("collections", [])
        r = self.http.get(f"{self.base_url}/admin/cores", params={"action": "STATUS", "core": self.core})
        r.raise_for_status()
        return bool(r.json().get("status", {}).get(self.core))

    def create_core(self) -> None:
        """Create the core (standalone) or the collection (SolrCloud) with the built-in _default configset."""
        if self.is_cloud():
            params = {"action": "CREATE", "name": self.core, "numShards": 1, "replicationFactor": 1}
            r = self.http.get(f"{self.base_url}/admin/collections", params=params)
        else:
            r = self.http.get(f"{self.base_url}/admin/cores",
                              params={"action": "CREATE", "name": self.core, "configSet": "_default"})
        r.raise_for_status()

    def _schema(self, command: dict) -> None:
        r = self.http.post(f"{self.base_url}/{self.core}/schema", json=command)
        r.raise_for_status()

    def ensure_schema(self) -> None:
        """Add our vector type and fields. Safe to run twice."""
        existing = self.http.get(f"{self.base_url}/{self.core}/schema/fields").json()
        names = {f["name"] for f in existing.get("fields", [])}
        types = {t["name"] for t in self.http.get(f"{self.base_url}/{self.core}/schema/fieldtypes")
                 .json().get("fieldTypes", [])}
        if VECTOR_TYPE not in types:
            self._schema({"add-field-type": {
                "name": VECTOR_TYPE, "class": "solr.DenseVectorField",
                "vectorDimension": self.dim, "similarityFunction": "cosine"}})
        wanted = [
            {"name": "title", "type": "text_general", "stored": True},
            {"name": "text", "type": "text_general", "stored": True},
            {"name": "source", "type": "string", "stored": True},
            {"name": "vector", "type": VECTOR_TYPE, "indexed": True, "stored": True},
        ]
        for field in wanted:
            if field["name"] not in names:
                self._schema({"add-field": field})

    # ---- data --------------------------------------------------------------
    def add(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        docs = [{"id": c.id, "title": c.title, "text": c.text, "source": c.source, "vector": v}
                for c, v in zip(chunks, vectors, strict=True)]
        r = self.http.post(f"{self.base_url}/{self.core}/update", params={"commit": "true"}, json=docs)
        r.raise_for_status()

    def delete_all(self) -> None:
        r = self.http.post(f"{self.base_url}/{self.core}/update", params={"commit": "true"},
                           json={"delete": {"query": "*:*"}})
        r.raise_for_status()

    # ---- search ------------------------------------------------------------
    def _query(self, body: dict) -> list[dict]:
        r = self.http.post(f"{self.base_url}/{self.core}/query", json=body)
        r.raise_for_status()
        return r.json()["response"]["docs"]

    @staticmethod
    def _to_chunk(d: dict) -> Chunk:
        one = lambda x: x[0] if isinstance(x, list) else x
        return Chunk(id=one(d["id"]), text=one(d.get("text", "")), source=one(d.get("source", "")),
                     title=one(d.get("title", "")))

    def keyword_search(self, query: str, k: int = 5) -> list[tuple[Chunk, float]]:
        """BM25 keyword search with the edismax parser, title counts double."""
        docs = self._query({"query": query, "limit": k, "fields": "id,title,text,source,score",
                            "params": {"defType": "edismax", "qf": "title^2 text"}})
        return [(self._to_chunk(d), d.get("score", 0.0)) for d in docs]

    def vector_search(self, vector: list[float], k: int = 5) -> list[tuple[Chunk, float]]:
        knn = f"{{!knn f=vector topK={k}}}{list(map(float, vector))}"
        docs = self._query({"query": knn, "limit": k, "fields": "id,title,text,source,score"})
        return [(self._to_chunk(d), d.get("score", 0.0)) for d in docs]

    def hybrid_search(self, query: str, vector: list[float], k: int = 5) -> list[tuple[Chunk, float]]:
        kw = [c for c, _ in self.keyword_search(query, k=20)]
        vec = [c for c, _ in self.vector_search(vector, k=20)]
        return rrf([kw, vec])[:k]

    def facet_sources(self) -> dict[str, int]:
        """Facets: how many chunks per source file. Shows what Solr can do beyond RAG."""
        r = self.http.post(f"{self.base_url}/{self.core}/query", json={
            "query": "*:*", "limit": 0,
            "facet": {"by_source": {"type": "terms", "field": "source"}}})
        r.raise_for_status()
        buckets = r.json()["facets"]["by_source"]["buckets"]
        return {b["val"]: b["count"] for b in buckets}