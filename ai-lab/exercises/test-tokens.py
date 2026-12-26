import tiktoken

enc = tiktoken.get_encoding("cl100k_base")


def show_tokens(text):
    tokens = enc.encode(text)
    print(f"Text: {text}")
    print(f"Total tokens: {len(tokens)}")

    # فك كل توكن لوحده عشان تشوف اتقطع إزاي
    pieces = [enc.decode([t]) for t in tokens]
    print(f"Tokens IDs: {tokens}")
    print(f"Pieces: {pieces}\n")


show_tokens("Where is my order?")
show_tokens("فين الأوردر بتاعى")
