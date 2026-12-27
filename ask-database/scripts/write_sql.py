from ask_database.config import get_settings
from ask_database.llm import LLM
from ask_database.schema import get_schema_text
from ask_database.sql_writer import write_sql

settings = get_settings()
llm = LLM(settings)
schema = get_schema_text(settings.db_path)

while question := input("Question> ").strip():
    print(write_sql(llm, schema, question))
    print()