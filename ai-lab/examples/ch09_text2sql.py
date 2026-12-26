"""Chapter 9: ask the database in plain English."""

import sys

from shop_ai.config import get_settings
from shop_ai.db import connect
from shop_ai.llm import get_chat_model
from shop_ai.text2sql import TextToSQL, answer_from_rows

question = " ".join(sys.argv[1:]) or "Which city has the most customers?"
llm = get_chat_model()
result = TextToSQL(llm, connect(get_settings().db_path)).ask(question)
print("SQL    :", result["sql"])
print("ROWS   :", result["rows"][:5])
print("ANSWER :", answer_from_rows(llm, result))
