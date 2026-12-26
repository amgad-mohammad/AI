"""Chapter 4: the smallest useful FastAPI app.   Run: uv run uvicorn examples.ch04_hello_api:app --reload"""

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Hello API")


class Greeting(BaseModel):
    name: str = Field(min_length=1)
    shout: bool = False


@app.get("/hello/{name}")
def hello(name: str, times: int = Query(1, ge=1, le=5)):
    return {"message": " ".join([f"Hello {name}!"] * times)}


@app.post("/greet")
def greet(body: Greeting):
    text = f"Welcome, {body.name}"
    return {"message": text.upper() if body.shout else text}
