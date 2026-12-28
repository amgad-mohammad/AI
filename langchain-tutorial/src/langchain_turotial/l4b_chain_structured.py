from typing import Literal
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from llm import get_llm


class Ticket(BaseModel):
    category: Literal["billing", "delivery", "technical", "other"]
    priority: Literal["low", "medium", "high"]
    summary: str

prompt = ChatPromptTemplate.from_messages([
("system", "You triage customer support messages."),
("human", "{message}"),
])

chain = prompt | get_llm().with_structured_output(Ticket)
for text in ["I was charged twice for order 5531", "How do I change my password?"]:
    print(chain.invoke({"message": text}))