import sqlite3

from ask_database.config import ROOT, get_settings


def main() -> None:
    settings = get_settings()
    settings.db_path.unlink(missing_ok=True)          # start from an empty file
    script = (ROOT / "data" / "shop.sql").read_text(encoding="utf-8")

    conn = sqlite3.connect(settings.db_path)
    conn.executescript(script)                         # run every statement in the file
    for table in ("customers", "products", "orders", "order_items"):
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table:<12} {count} rows")
    conn.close()
    print(f"Created {settings.db_path}")


if __name__ == "__main__":
    main()