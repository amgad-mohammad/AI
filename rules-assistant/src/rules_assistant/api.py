from fastapi import FastAPI
from pydantic import BaseModel, Field

from rules_assistant.config import get_settings
from rules_assistant.rag import RulesAssistant


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AskResponse(BaseModel):
    answer: str
    sources: list[str]


app = FastAPI(title="Rules Assistant")
bot = RulesAssistant(get_settings())


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    return bot.ask(request.question)