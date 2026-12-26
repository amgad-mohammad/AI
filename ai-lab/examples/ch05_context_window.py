"""Chapter 5: the context window is a budget. Count it, then overflow it on purpose."""

import tiktoken

from shop_ai.config import get_settings
from shop_ai.raw import RawChat

enc = tiktoken.get_encoding("cl100k_base")  # a rough counter; every model has its own tokenizer
text = "Ahmed ordered a laptop bag. " * 400
print("characters:", len(text), "| approx tokens:", len(enc.encode(text)))

chat = RawChat()
secret = [{"role": "user", "content": "My secret word is PINEAPPLE.\n" + text + "\nWhat is my secret word?"}]
print("num_ctx =", get_settings().ollama_num_ctx)
print("answer:", chat.chat(secret)["content"][:200])
print("usage:", chat.chat(secret)["usage"])
print("Now set OLLAMA_NUM_CTX=2048 in .env and run again. Does the model still know the word?")
