import pytest

from shop_ai.text2sql import TextToSQL, UnsafeSQL, clean_sql, validate_sql
from tests.fakes import ScriptedChatModel


def test_clean_sql_removes_fences():
    assert clean_sql("```sql\nSELECT 1;\n```") == "SELECT 1"


def test_adds_limit():
    assert "LIMIT 50" in validate_sql("SELECT * FROM orders")


def test_keeps_existing_limit():
    assert validate_sql("SELECT * FROM orders LIMIT 3").count("LIMIT") == 1


@pytest.mark.parametrize("bad", [
    "DELETE FROM orders",
    "DROP TABLE orders",
    "UPDATE orders SET status='shipped'",
    "SELECT 1; SELECT 2",
    "SELECT * FROM sqlite_master",
    "SELECT * FROM secrets",
    "INSERT INTO customers VALUES (1,'x','y','z')",
])
def test_rejects_bad_sql(bad):
    with pytest.raises(UnsafeSQL):
        validate_sql(bad)


def test_cte_allowed():
    validate_sql("WITH t AS (SELECT * FROM orders) SELECT * FROM t")


def test_ask_runs_query(conn):
    llm = ScriptedChatModel(script=["SELECT COUNT(*) AS n FROM orders WHERE status='shipped'"])
    result = TextToSQL(llm, conn).ask("How many orders are shipped?")
    assert result["rows"] == [{"n": 7}]


def test_ask_repairs_once(conn):
    llm = ScriptedChatModel(script=["SELECT nope FROM orders", "SELECT COUNT(*) AS n FROM orders"])
    result = TextToSQL(llm, conn).ask("count orders")
    assert result["rows"] == [{"n": 20}]
    assert "nope" not in result["sql"]


def test_ask_gives_up_after_repair(conn):
    llm = ScriptedChatModel(script=["DROP TABLE orders", "DELETE FROM orders"])
    result = TextToSQL(llm, conn).ask("destroy")
    assert result["rows"] == [] and "error" in result


def test_readonly_connection_blocks_writes(conn):
    import sqlite3

    with pytest.raises(sqlite3.OperationalError):
        conn.execute("DELETE FROM orders")
