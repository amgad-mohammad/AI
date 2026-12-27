from fastapi import FastAPI
from pydantic import BaseModel, Field

from ask_database.assistant import Assistant
from ask_database.config import get_settings


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class AskResponse(BaseModel):
    answer: str
    sql: str | None
    rows: list[dict]


app = FastAPI(title="Ask the Database")
assistant = Assistant(get_settings())


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    return assistant.ask(request.question)