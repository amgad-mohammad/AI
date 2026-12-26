"""Chapter 14: LangChain in four small steps."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from shop_ai.lc_agent import build_agent
from shop_ai.llm import get_chat_model
from shop_ai.schemas import Intent

llm = get_chat_model()

# 1) A chain: prompt | model | parser
chain = ChatPromptTemplate.from_template("Translate to Arabic: {text}") | llm | StrOutputParser()
print(chain.invoke({"text": "Your order has shipped."}))

# 2) Structured output in one line
print(llm.with_structured_output(Intent).invoke("Where is order 5531?"))

# 3) An agent with tools (the loop from Chapter 8, done for you)
agent = build_agent(llm)
out = agent.invoke({"messages": [("user", "What is the status of order 5531 and what is its total?")]})
for m in out["messages"]:
    print(f"[{m.type}]", (m.content or str(m.tool_calls))[:120])
