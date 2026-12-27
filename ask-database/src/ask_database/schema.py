from pathlib import Path

from ask_database.database import connect_readonly


def get_schema_text(db_path: Path, sample_rows: int = 2) -> str:
    """Describe every table (CREATE statement + a few example rows) as plain text."""
    conn = connect_readonly(db_path)
    tables = conn.execute(
        "SELECT name, sql FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()

    parts = []
    for table in tables:
        rows = conn.execute(f"SELECT * FROM {table['name']} LIMIT {sample_rows}").fetchall()
        examples = "; ".join(str(tuple(row)) for row in rows)
        parts.append(f"{table['sql']};\n-- example rows: {examples}")
    conn.close()
    return "\n\n".join(parts)



def list_tables(db_path: Path) -> set[str]:
    """Names of the tables that really exist in the database (lowercase)."""
    conn = connect_readonly(db_path)
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    conn.close()
    return {row["name"].lower() for row in rows}