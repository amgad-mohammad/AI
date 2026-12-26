"""Where chunks live. Two implementations behind one interface (Chapters 10-13):

- InMemoryStore : numpy, no server. Great for learning and tests.
- SolrStore     : see solr.py. Real search engine.
"""

import re
from typing import Protocol

import numpy as np

from shop_ai.chunking import Chunk


class Store(Protocol):
    def add(self, chunks: list[Chunk], vectors: list[list[float]]) -> None: ...
    def vector_search(self, vector: list[float], k: int = 5) -> list[tuple[Chunk, float]]: ...
    def keyword_search(self, query: str, k: int = 5) -> list[tuple[Chunk, float]]: ...


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


class InMemoryStore:
    def __init__(self) -> None:
        self.chunks: list[Chunk] = []
        self.matrix = np.zeros((0, 0))

    def add(self, chunks, vectors):
        new = np.array(vectors, dtype=float)
        self.matrix = new if not len(self.chunks) else np.vstack([self.matrix, new])
        self.chunks += chunks

    def vector_search(self, vector, k=5):
        if not self.chunks:
            return []
        q = np.array(vector, dtype=float)
        sims = self.matrix @ q / (np.linalg.norm(self.matrix, axis=1) * np.linalg.norm(q) + 1e-12)
        top = np.argsort(-sims)[:k]
        return [(self.chunks[i], float(sims[i])) for i in top]

    def keyword_search(self, query, k=5):
        """A tiny keyword scorer: share of query words found in the chunk (Solr's BM25 is smarter)."""
        words = set(tokenize(query))
        scored = []
        for c in self.chunks:
            have = set(tokenize(c.text))
            score = len(words & have) / (len(words) or 1)
            if score > 0:
                scored.append((c, score))
        return sorted(scored, key=lambda x: -x[1])[:k]


def rrf(rankings: list[list[Chunk]], k: int = 60) -> list[tuple[Chunk, float]]:
    """Reciprocal Rank Fusion: merge several ranked lists. Score = sum of 1/(k + rank)."""
    scores: dict[str, float] = {}
    by_id: dict[str, Chunk] = {}
    for ranking in rankings:
        for rank, chunk in enumerate(ranking, start=1):
            scores[chunk.id] = scores.get(chunk.id, 0.0) + 1.0 / (k + rank)
            by_id[chunk.id] = chunk
    return [(by_id[i], s) for i, s in sorted(scores.items(), key=lambda x: -x[1])]


def hybrid_search(store: Store, query: str, vector: list[float], k: int = 5):
    """Keyword + vector search, merged with RRF. Works with any Store."""
    kw = [c for c, _ in store.keyword_search(query, k=20)]
    vec = [c for c, _ in store.vector_search(vector, k=20)]
    return rrf([kw, vec])[:k]
