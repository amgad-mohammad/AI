from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from config import get_settings
from llm import get_llm
settings = get_settings()
embeddings = OllamaEmbeddings(model=settings.EMBEDDING_MODEL,
base_url=settings.OLLAMA_URL)
store = InMemoryVectorStore(embeddings)
store.add_texts([
"Working hours are 9:00 to 17:00, Sunday to Thursday.",
"Employees get 21 days of paid annual leave per year.",
"Remote work is allowed on Tuesdays with manager approval.",
"Expenses above 500 EGP need a receipt and manager approval.",
])
# Search by meaning, no LLM involved yet
for doc in store.similarity_search("Can I work from home?", k=2):
    print("FOUND:", doc.page_content)

@tool
def search_rules(query: str) -> str:
    """Search the company rules and return the most relevant lines."""
    docs = store.similarity_search(query, k=2)
    return "\n".join(d.page_content for d in docs)

agent = create_agent(
    model=get_llm(),
    tools=[search_rules],
    system_prompt="Answer only from the company rules returned by the tool.If they do not say, say so."
)

result = agent.invoke({"messages": [("human", "How many vacation days do I get?")]})
print(result["messages"][-1].content)