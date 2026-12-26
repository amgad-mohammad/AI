"""Search INSIDE a text file by meaning.   (this is the retrieval half of RAG, without the LLM)

Run:   uv run python scripts/doc_search_demo.py my_notes.md
Then type questions. Press Enter on an empty line to stop.

The file can be any .md / .txt. Use headings ("# Title", "## Section") to help the chunking.
"""

import sys
from pathlib import Path

import httpx

from shop_ai.chunking import chunk_markdown
from shop_ai.config import get_settings
from shop_ai.llm import get_embedder

NAME = "docs_demo"


def check(resp: httpx.Response) -> None:
    """Like raise_for_status, but shows Solr's own error message."""
    if resp.status_code >= 400:
        sys.exit(f"Solr error {resp.status_code}: {resp.text[:3000]}")


def prepare_collection(http: httpx.Client, base: str, dim: int) -> None:
    """Create the collection and its fields. Starts EMPTY every run (deletes the old collection)."""
    have = http.get(f"{base}/admin/collections", params={"action": "LIST"}).json()["collections"]
    if NAME in have:
        http.get(f"{base}/admin/collections", params={"action": "DELETE", "name": NAME}).raise_for_status()
    http.get(f"{base}/admin/collections", params={
        "action": "CREATE", "name": NAME, "numShards": 1, "replicationFactor": 1}).raise_for_status()
    url = f"{base}/{NAME}/schema"
    types = {t["name"] for t in http.get(f"{url}/fieldtypes").json()["fieldTypes"]}
    kind = "replace-field-type" if "doc_vector" in types else "add-field-type"
    check(http.post(url, json={kind: {
        "name": "doc_vector", "class": "solr.DenseVectorField", "vectorDimension": dim,
        "similarityFunction": "cosine"}}))
    have = {f["name"] for f in http.get(f"{url}/fields").json()["fields"]}
    for field in [{"name": "title", "type": "text_general", "stored": True},
                  {"name": "text", "type": "text_general", "stored": True},
                  {"name": "vector", "type": "doc_vector", "indexed": True, "stored": True}]:
        kind = "replace-field" if field["name"] in have else "add-field"
        check(http.post(url, json={kind: field}))


def index_chunks(http: httpx.Client, base: str, chunks, vectors) -> None:
    docs = [{"id": c.id, "title": c.title, "text": c.text, "vector": v}
            for c, v in zip(chunks, vectors, strict=True)]
    http.post(f"{base}/{NAME}/update", params={"commit": "true"}, json=docs).raise_for_status()


def search(http: httpx.Client, base: str, vector: list[float], k: int = 3) -> list[dict]:
    body = {"query": f"{{!knn f=vector topK={k}}}{vector}", "limit": k, "fields": "id,title,text,score"}
    return http.post(f"{base}/{NAME}/query", json=body).json()["response"]["docs"]


def first(value):
    return value[0] if isinstance(value, list) else value


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: uv run python scripts/doc_search_demo.py FILE.md")
    s, embedder = get_settings(), get_embedder()

    chunks = chunk_markdown(Path(sys.argv[1]).read_text(encoding="utf-8"), Path(sys.argv[1]).name)
    print(f"The file was cut into {len(chunks)} chunks:")
    for c in chunks:
        print(f"  {c.id:<22} {c.text[:60]!r}...")

    vectors = embedder.embed_documents([c.text for c in chunks])
    with httpx.Client(timeout=60) as http:
        prepare_collection(http, s.solr_url, len(vectors[0]))
        index_chunks(http, s.solr_url, chunks, vectors)
        print(f"Indexed {len(chunks)} chunks into Solr ({len(vectors[0])} numbers each).\n")
        while question := input("Question> ").strip():
            for d in search(http, s.solr_url, embedder.embed_query(question)):
                print(f"  {d['score']:.2f}  [{first(d['title'])}]  {first(d['text'])[:110]!r}")