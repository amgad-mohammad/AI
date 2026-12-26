"""Tiny evaluation helpers (Chapters 13 and 19). Numbers, not feelings."""

import json
from pathlib import Path

from shop_ai.db import query
from shop_ai.rag import retrieve
from shop_ai.text2sql import TextToSQL, run_sql


def load_cases(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def retrieval_hit_rate(store, embedder, cases: list[dict], *, k: int = 3, mode: str = "hybrid") -> float:
    """Share of questions where the correct source file is inside the top-k chunks."""
    hits = 0
    for case in cases:
        sources = {c.source for c in retrieve(store, embedder, case["question"], k=k, mode=mode)}
        hits += case["source"] in sources
    return hits / len(cases)


def sql_accuracy(t2s: TextToSQL, conn, cases: list[dict]) -> float:
    """Execution accuracy: does the generated SQL return the same rows as the golden SQL?"""
    ok = 0
    for case in cases:
        got = t2s.ask(case["question"])
        want = query(conn, case["golden_sql"])
        ok += got.get("rows") == want
    return ok / len(cases)


def safe_rows(conn, sql: str):
    return run_sql(conn, sql)
