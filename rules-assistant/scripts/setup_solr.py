from rules_assistant.config import Settings
from rules_assistant.solr_store import SolrStore

s = Settings()
store = SolrStore(s)
store.create_collection()
print(f"1. collection '{s.collection}' created (empty)")
store.define_fields()
print(f"2. fields defined: title, text, source, vector ({s.embed_dim} numbers)")