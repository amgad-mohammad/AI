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

for t in [add_numbers, multiply_numbers]:
    print(t.name, "|", t.description)
    print(t.args)

# A tool is just a function you can run yourself
print(add_numbers.invoke({"a": 50, "b": 60}))
print(multiply_numbers.invoke({"a": 7, "b": 6}))