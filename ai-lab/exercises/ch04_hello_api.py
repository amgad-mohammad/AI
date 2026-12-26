from fastapi import FastAPI, Query
from models import  Greeting

app = FastAPI(
    title="Order Management API",
    description="API for calculating and managing shipped orders.",
    version="1.0.0"
)

@app.get("/hello/{name}")
def hello(name: str, times: int = Query(1, ge=1, le=5)):
    message = f"hello {name} " * times
    return {"message": message.strip()} # remove any extra spaces

@app.post("/greet")
def greeting(body:Greeting):
    text = f"Welcome, {body.name}"
    return {"message": text.upper() if body.shout else text}