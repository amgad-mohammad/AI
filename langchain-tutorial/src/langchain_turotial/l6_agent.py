from langchain.tools import tool
from langchain.agents import create_agent
from langchain_core.messages import AnyMessage, HumanMessage
from typing import Any
from llm import get_llm

@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b

@tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers and return the product."""
    return a * b

agent= create_agent(
            model=get_llm(),
            tools=[add_numbers,multiply_numbers],
            system_prompt="You are a careful math helper. Always use the tools for arithmetic."
            )

messages: list[AnyMessage | dict[str, Any]] = [HumanMessage(content="What is (50 + 60) * 2?")]
result = agent.invoke({"messages": messages})
for m in result["messages"]:
    print(type(m).__name__, "|", m.content or m.tool_calls)

print("ANSWER:", result["messages"][-1].content) # The last message the agent added to the message list