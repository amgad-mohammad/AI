import httpx

from rules_assistant.config import Settings


class Embedder:
    def __init__(self, settings: Settings):
        self.s = settings
        self.http = httpx.Client(timeout=120)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Turn each text into a vector (a list of numbers)."""
        vectors = []
        for i in range(0, len(texts), 32):  # send 32 texts at a time
            r = self.http.post(f"{self.s.ollama_url}/api/embed",
                               json={"model": self.s.embed_model, "input": texts[i:i + 32]})
            r.raise_for_status()
            vectors += r.json()["embeddings"]
        return vectors