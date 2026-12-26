"""Question -> SQL -> rows -> answer, with guard rails (Chapter 9)."""

import sqlite3

import sqlglot
from sqlglot import exp

from shop_ai.db import query, schema_text

ALLOWED_TABLES = {"customers", "products", "orders", "order_items"}
MAX_ROWS = 50


class UnsafeSQL(ValueError):
    """Raised when the SQL the model wrote is not allowed."""


SYSTEM_PROMPT = """You write SQLite queries for a small shop database.
Rules:
- Return ONLY one SELECT statement. No explanations, no markdown.
- Use only these tables and columns:

{schema}

- Dates are text like '2026-10-31'. Money columns are in EGP.
- Order statuses: pending, shipped, delivered, cancelled, returned.
- Always keep the result small (use LIMIT)."""


def clean_sql(text: str) -> str:
    """Models like to wrap SQL in markdown fences. Remove them."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip().rstrip(";").strip()


def validate_sql(sql: str, *, max_rows: int = MAX_ROWS) -> str:
    """Return safe SQL (with a LIMIT) or raise UnsafeSQL."""
    try:
        statements = sqlglot.parse(sql, read="sqlite")
    except sqlglot.errors.ParseError as e:
        raise UnsafeSQL(f"Cannot parse SQL: {e}") from e
    if len(statements) != 1 or statements[0] is None:
        raise UnsafeSQL("Exactly one statement is allowed")
    tree = statements[0]
    if not isinstance(tree, exp.Select):
        raise UnsafeSQL("Only SELECT is allowed")
    cte_names = {c.alias_or_name for c in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if table.name not in ALLOWED_TABLES | cte_names:
            raise UnsafeSQL(f"Table not allowed: {table.name}")
    limit = tree.args.get("limit")
    if limit is None:
        tree = tree.limit(max_rows)
    return tree.sql(dialect="sqlite")


def run_sql(conn: sqlite3.Connection, sql: str) -> list[dict]:
    return query(conn, validate_sql(sql))


class TextToSQL:
    """Small class so the LLM and the DB can be swapped in tests."""

    def __init__(self, llm, conn: sqlite3.Connection):
        self.llm, self.conn = llm, conn
        self.system = SYSTEM_PROMPT.format(schema=schema_text(conn))

    def generate(self, question: str, error: str | None = None, previous: str | None = None) -> str:
        messages = [("system", self.system), ("human", question)]
        if error and previous:
            messages += [("ai", previous),
                         ("human", f"That SQL failed: {error}\nWrite a corrected SELECT.")]
        return clean_sql(self.llm.invoke(messages).content)

    def ask(self, question: str) -> dict:
        """Generate, validate, run. One automatic repair attempt on failure."""
        sql, error = self.generate(question), None
        for attempt in range(2):
            try:
                rows = run_sql(self.conn, sql)
                return {"question": question, "sql": sql, "rows": rows}
            except (UnsafeSQL, sqlite3.Error) as e:
                error = str(e)
                if attempt == 0:
                    sql = self.generate(question, error=error, previous=sql)
        return {"question": question, "sql": sql, "rows": [], "error": error}


def answer_from_rows(llm, result: dict) -> str:
    """Second LLM call: turn rows into a short, friendly answer."""
    if result.get("error"):
        return "Sorry, I could not answer that from the data."
    prompt = (f"Question: {result['question']}\nSQL result rows (JSON): {result['rows']}\n"
              "Answer the question in one or two short sentences using ONLY these rows.")
    return llm.invoke(prompt).content
