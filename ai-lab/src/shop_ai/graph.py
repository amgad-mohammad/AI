"""The Shop Assistant as a LangGraph graph (Chapters 15 and 18).

        START -> router --+--> order  --+
                          +--> sql    --+
                          +--> rag    --+--> END
                          +--> cancel --+   (pauses for human approval)
                          +--> chat   --+
"""

from typing import Literal

from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.types import Command, interrupt

from shop_ai import rag
from shop_ai.schemas import Intent
from shop_ai.text2sql import TextToSQL, answer_from_rows
from shop_ai.tools import cancel_order_in_db, get_order_status

ROUTER_PROMPT = ("Classify the last customer message. Use order_status for questions about one order, "
                 "product_search for questions about products or sales numbers, policy_question for "
                 "returns/shipping/warranty/payment rules, cancel_order when the customer wants to cancel.")


class State(MessagesState):
    intent: dict | None  # plain dict (Intent.model_dump()): checkpoints store simple data best


def last_user_text(state: State) -> str:
    return state["messages"][-1].content


def build_graph(llm, conn, store, embedder, checkpointer=None):
    router_llm = llm.with_structured_output(Intent)
    sql = TextToSQL(llm, conn)

    def router(state: State) -> dict:
        history = [("system", ROUTER_PROMPT)] + [(m.type, m.content) for m in state["messages"][-4:]]
        return {"intent": router_llm.invoke(history).model_dump()}

    def pick(state: State) -> Literal["order", "sql", "rag", "cancel", "chat"]:
        return {"order_status": "order", "product_search": "sql", "policy_question": "rag",
                "cancel_order": "cancel"}.get(state["intent"]["intent"], "chat")

    def order(state: State) -> dict:
        oid = state["intent"]["order_id"]
        if oid is None:
            return {"messages": [AIMessage("Which order number do you mean?")]}
        info = get_order_status.invoke({"order_id": oid})
        if "error" in info:
            return {"messages": [AIMessage(info["error"])]}
        text = llm.invoke(f"Tell the customer about their order in one friendly sentence. Data: {info}")
        return {"messages": [AIMessage(text.content)]}

    def sql_node(state: State) -> dict:
        result = sql.ask(last_user_text(state))
        return {"messages": [AIMessage(answer_from_rows(llm, result))]}

    def rag_node(state: State) -> dict:
        res = rag.answer(llm, store, embedder, last_user_text(state))
        cites = ", ".join(sorted({s["source"] for s in res["sources"]}))
        return {"messages": [AIMessage(f"{res['answer']}\n\nSources: {cites}")]}

    def cancel(state: State) -> dict:
        oid = state["intent"]["order_id"]
        if oid is None:
            return {"messages": [AIMessage("Which order number do you want to cancel?")]}
        approved = interrupt({"action": "cancel_order", "order_id": oid,
                              "question": f"Cancel order {oid}? (yes/no)"})
        if str(approved).lower() not in ("yes", "y", "true"):
            return {"messages": [AIMessage("OK, I did not cancel anything.")]}
        result = cancel_order_in_db(oid)
        msg = (f"Order {oid} is cancelled." if result["ok"] else f"I could not cancel it: {result['reason']}.")
        return {"messages": [AIMessage(msg)]}

    def chat(state: State) -> dict:
        reply = llm.invoke([("system", "You are a friendly shop assistant. Keep answers short.")]
                           + [(m.type, m.content) for m in state["messages"]])
        return {"messages": [AIMessage(reply.content)]}

    g = StateGraph(State)
    for name, fn in [("router", router), ("order", order), ("sql", sql_node), ("rag", rag_node),
                     ("cancel", cancel), ("chat", chat)]:
        g.add_node(name, fn)
    g.add_edge(START, "router")
    g.add_conditional_edges("router", pick)
    for name in ("order", "sql", "rag", "cancel", "chat"):
        g.add_edge(name, END)
    return g.compile(checkpointer=checkpointer or InMemorySaver())


def ask(graph, text: str, thread_id: str = "default", config: dict | None = None) -> dict:
    """Send one message. Returns {'reply': ...} or {'interrupt': {...}} when approval is needed."""
    cfg = {"configurable": {"thread_id": thread_id}, **(config or {})}
    return _result(graph.invoke({"messages": [("user", text)]}, cfg))


def resume(graph, decision: str, thread_id: str = "default", config: dict | None = None) -> dict:
    cfg = {"configurable": {"thread_id": thread_id}, **(config or {})}
    return _result(graph.invoke(Command(resume=decision), cfg))


def _result(out: dict) -> dict:
    if out.get("__interrupt__"):
        return {"interrupt": out["__interrupt__"][0].value}
    return {"reply": out["messages"][-1].content}
