# --- 1) Load settings ---------------------------------------------------
from dotenv import load_dotenv

# Reads your .env file and puts LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and
# LANGFUSE_BASE_URL into the environment. Langfuse finds its keys there,
# so we never write keys in the code. Call it BEFORE using Langfuse.
load_dotenv()

# --- 2) Imports ---------------------------------------------------------
from langfuse import get_client                       # noqa: E402  (the Langfuse connection)
from langfuse.langchain import CallbackHandler        # noqa: E402  (the "spy" that watches LangChain)
from langchain.agents import create_agent             # noqa: E402
from langchain.tools import tool                      # noqa: E402

from llm import get_llm                               # noqa: E402


# --- 3) A tool (same as Lesson 5) ---------------------------------------
@tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


# --- 4) The agent (same as Lesson 6) ------------------------------------
agent = create_agent(model=get_llm(), tools=[add_numbers])

# --- 5) The Langfuse handler --------------------------------------------
# A callback handler is a listener. LangChain tells it about every step
# (model call, tool call, result), and it sends them to Langfuse.
handler = CallbackHandler()

# --- 6) Run the agent WITH the handler ----------------------------------
# The only new thing is config={"callbacks": [handler]}.
# Without it the agent works the same, but nothing is recorded.
result = agent.invoke(
    {"messages": [("human", "What is 50 plus 60?")]},
    config={"callbacks": [handler]},
)

print(result["messages"][-1].content)

# --- 7) Send the data before the script ends ----------------------------
# Langfuse sends events in the background. A short script can exit before
# they are sent, so flush() sends everything now.
get_client().flush()