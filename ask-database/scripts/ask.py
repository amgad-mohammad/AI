from ask_database.assistant import Assistant
from ask_database.config import get_settings

assistant = Assistant(get_settings())

while question := input("Question> ").strip():
    result = assistant.ask(question)
    print(f"\nSQL:    {result['sql']}")
    print(f"Rows:   {len(result['rows'])}")
    print(f"Answer: {result['answer']}\n")