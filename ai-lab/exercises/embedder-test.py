from shop_ai.llm import get_embedder

emb = get_embedder()
# Ollama, model qwen3-embedding:0.6b
v = emb.embed_query("Can I send back a gift?")
print(len(v))# 1024
print(v[:3])# [0.012, -0.034, 0.008]

