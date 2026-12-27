import httpx

from ask_database.config import Settings


class LLM:
    def __init__(self, settings: Settings):
        self.s = settings
        self.http = httpx.Client(timeout=300)

    def chat(self, messages: list[dict]) -> str:
        """Send the messages to Ollama and return the text of the answer."""
        r = self.http.post(f"{self.s.OLLAMA_URL}/api/chat", json={
            "model": self.s.CHAT_MODEL,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {"temperature": 0},
        })
        r.raise_for_status()
        return r.json()["message"]["content"]