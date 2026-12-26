"""Chapter 15: the Shop Assistant graph with memory and human approval."""

from shop_ai.api.app import default_graph
from shop_ai.graph import ask, resume

graph = default_graph()
for text in ["Hi, I am Mona.", "What is my name?", "Where is order 5531?",
             "What is the return policy?", "How many products do you sell in each category?"]:
    print("you>", text)
    print("bot>", ask(graph, text, "demo")["reply"], "\n")

print("you> Cancel order 5524")
out = ask(graph, "Cancel order 5524", "demo")
print("graph paused:", out)
print("bot>", resume(graph, "no", "demo")["reply"])
