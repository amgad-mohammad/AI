"""Chapter 17: trace one conversation in Langfuse."""

from shop_ai import observability
from shop_ai.api.app import default_graph
from shop_ai.graph import ask

graph = default_graph()
print("Langfuse enabled:", observability.langfuse_enabled())
with observability.trace_scope(session_id="demo-1", user_id="mona", tags=["workshop"]):
    print(ask(graph, "What is the return policy?", "demo-1", observability.run_config())["reply"])
observability.flush()  # short scripts must flush, or the trace may never leave your machine
