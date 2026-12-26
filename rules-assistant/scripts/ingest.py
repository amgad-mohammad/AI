import sys
from pathlib import Path

from rules_assistant.chunking import chunk_by_headings
from rules_assistant.config import ROOT, get_settings
from rules_assistant.embeddings import Embedder
from rules_assistant.pdf_reader import read_pdf
from rules_assistant.solr_store import SolrStore

s = get_settings()
path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "company_rules.pdf"

text = read_pdf(path)
chunks = chunk_by_headings(text, path.name)
print(f"1. read {path.name}: {len(text)} characters, {len(chunks)} chunks")

vectors = Embedder(s).embed([c.text for c in chunks])
print(f"2. embedded: {len(vectors)} vectors of {len(vectors[0])} numbers")

SolrStore(s).add(chunks, vectors)
print(f"3. stored in Solr collection '{s.collection}'")