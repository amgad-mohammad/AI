from langchain.agents import create_agent
from langchain.tools import tool
from llm import get_llm

@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b
# 1) Stream a plain model: text arrives in small chunks
for chunk in get_llm().stream("Write one sentence about Cairo."):
    print(chunk.content, end="", flush=True)
print("\n")


# 2) Stream an agent: you see each step as it happens
agent = create_agent(model=get_llm(), tools=[add_numbers])
for step in agent.stream({"messages": [("human", "What is 50 plus 60?")]},
    stream_mode="values"):
    last = step["messages"][-1]
    print(type(last).__name__, "|", last.content or last.tool_calls)