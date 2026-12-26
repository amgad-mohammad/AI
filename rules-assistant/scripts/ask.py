from rules_assistant.rag import RulesAssistant
from rules_assistant.config import get_settings


assistant = RulesAssistant(get_settings())


while question := input("Question> ").strip():
    result = assistant.ask(question)
    print(result["answer"])
    for i, title in enumerate(result["sources"], start=1):
        print(f"  [{i}] {title}")
    print()