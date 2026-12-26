import httpx
from rules_assistant.config import Settings
from rules_assistant.chunking import Chunk


def first(value):
    """Solr returns text fields as lists, e.g. ['Sick Leave']. Take the first item."""
    return value[0] if isinstance(value, list) else value

def check(response: httpx.Response) -> httpx.Response:
    """Like raise_for_status, but shows Solr's own error message."""
    if response.status_code >= 400:
        raise RuntimeError(f"Solr error {response.status_code}: {response.text[:1500]}")
    return response


class SolrStore:
    def __init__(self, settings: Settings):
        self.s = settings
        self.http = httpx.Client(timeout=60)
        self.collections_url = f"{settings.solr_url}/admin/collections"
        self.schema_url = f"{settings.solr_url}/{settings.collection}/schema"

    def create_collection(self) -> None:
        """Create an EMPTY collection. If it already exists, delete it first."""
        r = check(self.http.get(self.collections_url, params={"action": "LIST"}))
        if self.s.collection in r.json()["collections"]:
            check(self.http.get(self.collections_url,
                                params={"action": "DELETE", "name": self.s.collection}))
        check(self.http.get(self.collections_url, params={
            "action": "CREATE", "name": self.s.collection,
            "numShards": 1, "replicationFactor": 1}))

    def define_fields(self) -> None:
        """The schema: which fields each document has."""
        types = {t["name"] for t in self.http.get(f"{self.schema_url}/fieldtypes").json()["fieldTypes"]}
        kind = "replace-field-type" if "rules_vector" in types else "add-field-type"
        check(self.http.post(self.schema_url, json={kind: {
            "name": "rules_vector", "class": "solr.DenseVectorField",
            "vectorDimension": self.s.embed_dim, "similarityFunction": "cosine"}}))

        have = {f["name"] for f in self.http.get(f"{self.schema_url}/fields").json()["fields"]}
        fields = [
            {"name": "title", "type": "text_general", "stored": True},
            {"name": "text", "type": "text_general", "stored": True},
            {"name": "source", "type": "string", "stored": True, "indexed": True},
            {"name": "vector", "type": "rules_vector", "stored": True, "indexed": True},
        ]
        for field in fields:
            kind = "replace-field" if field["name"] in have else "add-field"
            check(self.http.post(self.schema_url, json={kind: field}))

    def add(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        """Store the chunks (text + vector) in Solr, and make them searchable."""
        docs = [{"id": c.id, "title": c.title, "text": c.text, "source": c.source, "vector": v}
                for c, v in zip(chunks, vectors, strict=True)]
        check(self.http.post(f"{self.s.solr_url}/{self.s.collection}/update",

                             params={"commit": "true"}, json=docs))


    def search(self, vector: list[float], k: int = 3) -> list[dict]:
        """Find the k chunks whose meaning is closest to the vector."""
        body = {"query": f"{{!knn f=vector topK={k}}}{vector}", "limit": k,
                "fields": "title,text,source,score"}
        r = check(self.http.post(f"{self.s.solr_url}/{self.s.collection}/query", json=body))
        return [{key: first(value) for key, value in doc.items()}
                for doc in r.json()["response"]["docs"]]