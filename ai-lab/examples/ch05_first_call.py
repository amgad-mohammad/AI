"""Chapter 5: your first LLM call, tokens, and streaming (no framework)."""

from shop_ai.raw import RawChat

chat = RawChat()
messages = [{"role": "user", "content": "In one sentence: what is a vector database?"}]

reply = chat.chat(messages)
print(reply["content"])
print("tokens:", reply["usage"])  # prompt = what you sent, output = what the model wrote

print("\n--- streaming ---")
for piece in chat.stream(messages):
    print(piece, end="", flush=True)
print()
