from rules_assistant.config import get_settings
from rules_assistant.embeddings import Embedder
from rules_assistant.solr_store import SolrStore

s = get_settings()
embedder, store = Embedder(s), SolrStore(s)

while question := input("Question> ").strip():
    vector = embedder.embed([question])[0]
    for hit in store.search(vector, k=3):
        print(f"  {hit['score']:.2f}  {hit['title']}")
        print(f"        {hit['text'][:100]}...")