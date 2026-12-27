import sqlite3
from pathlib import Path


def connect_readonly(path: Path) -> sqlite3.Connection:
    """Open the database so that writing is impossible."""
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def run_query(conn: sqlite3.Connection, sql: str) -> list[dict]:
    """Run a query and return the rows as a list of dictionaries."""
    return [dict(row) for row in conn.execute(sql).fetchall()]