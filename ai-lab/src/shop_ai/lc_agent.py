"""LangChain agent: the model decides which tool to call (Chapters 14 and 8)."""

from langchain.agents import create_agent

from shop_ai.tools import READ_TOOLS

SYSTEM = ("You are the assistant of an online shop. Use the tools to get real data. "
          "Never invent order numbers, prices or statuses.")


def build_agent(llm, tools=None, checkpointer=None):
    return create_agent(llm, tools or READ_TOOLS, system_prompt=SYSTEM, checkpointer=checkpointer)
