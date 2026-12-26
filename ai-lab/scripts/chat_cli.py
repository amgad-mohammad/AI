"""Chat with the full Shop Assistant in the terminal.   Run: uv run python scripts/chat_cli.py"""

from shop_ai import observability
from shop_ai.api.app import default_graph
from shop_ai.graph import ask, resume

if __name__ == "__main__":
    graph, cfg = default_graph(), observability.run_config()
    print("Shop Assistant. Type 'quit' to exit.")
    while True:
        text = input("you> ").strip()
        if text in {"quit", "exit"}:
            break
        with observability.trace_scope(session_id="cli"):
            out = ask(graph, text, "cli", cfg)
            while "interrupt" in out:
                answer = input(f"approve? {out['interrupt']['question']} ")
                out = resume(graph, answer, "cli", cfg)
        print("bot>", out["reply"])
    observability.flush()
