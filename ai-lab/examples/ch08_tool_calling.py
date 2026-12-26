"""Chapter 8: tool calling by hand. The model asks, YOUR code runs the function."""

from shop_ai.raw import RawChat, run_tool_loop, tool_spec
from shop_ai.tools import get_order_status

tools = [tool_spec("get_order_status", "Look up one order by number.",
                   {"type": "object", "properties": {"order_id": {"type": "integer"}}, "required": ["order_id"]})]
functions = {"get_order_status": lambda order_id: get_order_status.invoke({"order_id": order_id})}

messages = [{"role": "system", "content": "You are a shop assistant. Use tools for order data."},
            {"role": "user", "content": "Where is order 5531 and when will it arrive?"}]
print(run_tool_loop(RawChat(), messages, tools, functions))
print("\nFull conversation, including the tool call:")
for m in messages:
    print(m["role"], "->", str(m.get("tool_calls") or m["content"])[:150])
