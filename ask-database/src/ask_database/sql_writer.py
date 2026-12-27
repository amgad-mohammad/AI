import re
from datetime import date

from ask_database.llm import LLM

SYSTEM = """You write SQLite queries for the database described below.

Rules:
- Write exactly ONE read-only SELECT query.
- Use only the tables and columns that appear in the schema.
- Return ONLY the SQL. No explanation, no markdown.
- If the question cannot be answered from this schema, or asks to change data
  (insert, update, delete, drop), return exactly: CANNOT_ANSWER

Today's date is {today}.

Schema:
{schema}
"""


def clean_sql(text: str) -> str:
    """Models often wrap SQL in ```sql fences or end it with ';'. Remove both."""
    text = text.strip()
    fenced = re.search(r"```(?:sql)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1)
    return text.strip().rstrip(";").strip()


def write_sql(llm: LLM, schema: str, question: str) -> str:
    system = SYSTEM.format(today=date.today().isoformat(), schema=schema)
    answer = llm.chat([
        {"role": "system", "content": system},
        {"role": "user", "content": question},
    ])
    return clean_sql(answer)