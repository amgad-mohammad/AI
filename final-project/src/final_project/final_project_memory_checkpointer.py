import sqlite3
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from llm import get_llm
from langchain.agents import create_agent
from config import DB_PATH

def get_schema() -> str:
    """Return the CREATE TABLE statements, so the model knows the tables."""
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
        rows = conn.execute("SELECT sql FROM sqlite_master WHERE type ='table'").fetchall()
    return "\n".join(r[0] for r in rows if r[0])

@tool
def add_numbers(a:float,b:float)->float:
    """Add two numbers and return the sum."""
    return a+b


@tool
def multiply_numbers(a:float,b:float)->float:
    """Multiply two numbers and return the product."""
    return a*b

@tool
def query_shop(sql: str) -> str:
    """Run ONE read-only SQLite SELECT query on the shop database and return
        the rows."""

    cleaned = sql.strip().rstrip(";")
    if not cleaned.lower().startswith("select") or ";" in cleaned:
        return "Error: only a single SELECT statement is allowed."
    try:
        # mode=ro: even a clever query cannot change the data
        with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
            rows = conn.execute(cleaned).fetchmany(30)
    except sqlite3.Error as error:
        return f"SQL error: {error}" # the model can read this and fix its query

    return str(rows) if rows else "No rows."

SYSTEM = f"""You are a shop assistant.
Use query_shop for any question about customers, products or orders.
Use add_numbers and multiply_numbers for arithmetic. Never calculate in your
head.
Database schema:
{get_schema()}
"""

agent= create_agent(
    model=get_llm(),
    tools=[add_numbers,multiply_numbers,query_shop],
    system_prompt=SYSTEM,
    checkpointer=InMemorySaver(),
)

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "shop-1"}}
    print("Ask about the shop. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit", ""}:
            break
        result = agent.invoke({"messages": [("human", question)]}, config)
        print("Bot:", result["messages"][-1].content)
