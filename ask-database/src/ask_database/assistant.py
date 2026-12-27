import json
import sqlite3

from ask_database.config import Settings
from ask_database.database import connect_readonly, run_query
from ask_database.llm import LLM
from ask_database.schema import get_schema_text, list_tables
from ask_database.sql_guard import UnsafeSQL, validate_sql
from ask_database.sql_writer import write_sql

ANSWER_SYSTEM = """You answer a question using ONLY the query result given by the user.
- Be short and clear. Write numbers exactly as they appear in the result.
- If the result is empty, say that no matching data was found.
- Never write SQL and never suggest commands."""


class Assistant:
    def __init__(self, settings: Settings, llm: LLM | None = None):
        self.s = settings
        self.llm = llm or LLM(settings)
        self.schema = get_schema_text(settings.db_path)
        self.tables = list_tables(settings.db_path)

    def ask(self, question: str) -> dict:
        # 1. the model writes SQL
        sql = write_sql(self.llm, self.schema, question)
        if sql.upper().startswith("CANNOT_ANSWER"):
            return {"answer": "I can only answer questions by reading data from the shop database.",
                    "sql": None, "rows": []}

        # 2. our code checks it
        try:
            safe_sql = validate_sql(sql, self.tables, self.s.max_rows)
        except UnsafeSQL as error:
            return {"answer": f"I cannot run that query: {error}", "sql": sql, "rows": []}

        # 3. run it on a read-only connection
        conn = connect_readonly(self.s.db_path)
        try:
            rows = run_query(conn, safe_sql)
        except sqlite3.Error as error:
            return {"answer": f"The query failed: {error}", "sql": safe_sql, "rows": []}
        finally:
            conn.close()

        # 4. the model turns the rows into an answer
        answer = self.llm.chat([
            {"role": "system", "content": ANSWER_SYSTEM},
            {"role": "user", "content": f"Question: {question}\n\nQuery result:\n"
                                        f"{json.dumps(rows, ensure_ascii=False, default=str)}"},
        ])
        return {"answer": answer, "sql": safe_sql, "rows": rows}