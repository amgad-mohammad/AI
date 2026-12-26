"""Tiny SQLite helpers. SQLite needs no server, so you can focus on the AI parts."""

import sqlite3
from pathlib import Path

from shop_ai.config import ROOT


def connect(db_path: Path | str, *, readonly: bool = True) -> sqlite3.Connection:
    """Open the database. Read-only by default: a safety net against bad SQL."""
    mode = "ro" if readonly else "rwc"
    conn = sqlite3.connect(f"file:{db_path}?mode={mode}", uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def query(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> list[dict]:
    """Run a SELECT and return rows as plain dictionaries."""
    return [dict(row) for row in conn.execute(sql, params).fetchall()]


def init_db(db_path: Path | str, sql_file: Path | None = None) -> None:
    """Create the database file from data/shop.sql."""
    sql_file = sql_file or ROOT / "data" / "shop.sql"
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(db_path, readonly=False)
    with conn:
        conn.executescript(sql_file.read_text(encoding="utf-8"))
    conn.close()


def schema_text(conn: sqlite3.Connection) -> str:
    """Return the CREATE TABLE statements. We will paste this into prompts (Chapter 9)."""
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return "\n\n".join(r[0] for r in rows)
