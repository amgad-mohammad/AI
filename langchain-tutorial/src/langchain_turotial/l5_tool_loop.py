from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import tool
from llm import get_llm

@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b

@tool
def multiply_numbers(a: float, b: float) -> float:
    """Multiply two numbers and return the product."""
    return a * b

tools = [add_numbers, multiply_numbers]
tools_by_name = {t.name: t for t in tools}
llm = get_llm().bind_tools(tools)
messages = [HumanMessage("What is 50 plus 60?")]
# Step 1: the model does not answer, it asks for a tool
ai = llm.invoke(messages)
messages.append(ai)
print("tool_calls:", ai.tool_calls)

# Step 2: YOUR code runs each requested tool
for call in ai.tool_calls:
    result = tools_by_name[call["name"]].invoke(call)
# returns a ToolMessage
    print("tool result:", result.content, "| answers call:", result.tool_call_id)
    messages.append(result)
# Step 3: send everything back so the model can write the final answer
final = llm.invoke(messages)
print(final.content)
print([type(m).__name__ for m in messages])