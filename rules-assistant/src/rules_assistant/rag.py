import httpx

from rules_assistant.config import Settings
from rules_assistant.embeddings import Embedder
from rules_assistant.solr_store import SolrStore

SYSTEM = """You answer employee questions about company rules.
Use ONLY the numbered context given by the user.

How to answer:
1. Write the facts from the context that relate to the question, in short words. Put the context number after each fact, like [1].
2. If those facts do not directly answer the question, add one more sentence: The rules do not say this directly.
3. If nothing in the context relates to the question, answer only: I could not find this in the company rules.
Never answer yes or no unless the context says it clearly.

Example 1
Context: [1] Working hours are 9:00 to 17:00, Sunday to Thursday.
Question: Can I work on Saturday?
Answer: Working hours are 9:00 to 17:00, Sunday to Thursday [1]. The rules do not say this directly.

Example 2
Context: [1] Employees get 21 days of annual leave.
Question: What is the dress code?
Answer: I could not find this in the company rules."""

def build_messages(question: str, hits: list[dict]) -> list[dict]:
    context = "\n\n".join(f"[{i}] {h['text']}" for i, h in enumerate(hits, start=1))
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]


class RulesAssistant:
    def __init__(self, settings: Settings):
        self.s = settings
        self.embedder = Embedder(settings)
        self.store = SolrStore(settings)
        self.http = httpx.Client(timeout=300)

    def ask(self, question: str, k: int = 3) -> dict:
        vector = self.embedder.embed([question])[0]          # 1. question -> numbers
        hits = self.store.search(vector, k=k)                # 2. find the closest chunks
        r = self.http.post(f"{self.s.ollama_url}/api/chat", json={   # 3. ask the LLM
            "model": self.s.chat_model,
            "messages": build_messages(question, hits),
            "stream": False,
            "think": False,
            "options": {"temperature": 0},
        })
        r.raise_for_status()
        return {"answer": r.json()["message"]["content"],
                "sources": [h["title"] for h in hits]}