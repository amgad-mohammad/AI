from pydantic import BaseModel,Field
from typing import Literal, cast
from llm import get_llm


class Ticket(BaseModel):
    category: Literal["billing", "delivery", "technical", "other"] = Field(
    description="The best matching category"
    )
    priority: Literal["low", "medium", "high"]
    summary: str = Field(description="One short sentence")

llm = get_llm().with_structured_output(Ticket)
ticket = cast(Ticket, llm.invoke("My order 5531 has not arrived and I travel on Friday!"))
print(type(ticket).__name__)
print(ticket.priority, "|", ticket.category)
print(ticket.model_dump())