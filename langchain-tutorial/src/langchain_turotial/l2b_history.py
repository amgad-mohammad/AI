from langchain.messages import AIMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from llm import get_llm

prompt = ChatPromptTemplate.from_messages([
("system", "You are a friendly assistant. Keep answers short."),
MessagesPlaceholder("history"),
("human", "{question}"),
])
history = [
HumanMessage("My name is Amgad."),
AIMessage("Nice to meet you, Amgad!"),
]
value = prompt.invoke({"history": history, "question": "What is my name?"})
print([type(m).__name__ for m in value.messages])
print(get_llm().invoke(value).content)