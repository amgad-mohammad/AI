"""Talk to the LLM with plain HTTP, no framework (Chapters 5-8).

Why? So you see what LangChain does for you later. Works with Ollama (native API) and Groq
(OpenAI-compatible API). Both are just JSON over HTTP.
"""

import json
from collections.abc import Callable, Iterator

import httpx

from shop_ai.config import Settings, get_settings


class RawChat:
    def __init__(self, settings: Settings | None = None, *, transport: httpx.BaseTransport | None = None):
        self.s = settings or get_settings()
        self.groq = self.s.llm_provider == "groq"
        self.model = self.s.groq_chat_model if self.groq else self.s.ollama_chat_model
        base = "https://api.groq.com/openai/v1" if self.groq else self.s.ollama_base_url
        headers = {"Authorization": f"Bearer {self.s.groq_api_key}"} if self.groq else {}
        self.http = httpx.Client(base_url=base, headers=headers, transport=transport, timeout=120)
        self.path = "/chat/completions" if self.groq else "/api/chat"

    # ---- build / parse -----------------------------------------------------
    def _payload(self, messages, *, tools=None, schema=None, stream=False, temperature=0.0) -> dict:
        p: dict = {"model": self.model, "messages": messages, "stream": stream}
        if self.groq:
            p["temperature"] = temperature
            if tools:
                p["tools"] = tools
            if schema:
                p["response_format"] = {"type": "json_schema",
                                        "json_schema": {"name": "answer", "schema": schema}}
        else:
            p["options"] = {"temperature": temperature, "num_ctx": self.s.ollama_num_ctx}
            p["think"] = bool(self.s.ollama_reasoning)
            if tools:
                p["tools"] = tools
            if schema:
                p["format"] = schema  # Ollama accepts a JSON Schema here
        return p

    def _message(self, data: dict) -> dict:
        """Normalize both providers to {'role','content','tool_calls':[{'id','name','args'}]}."""
        msg = data["choices"][0]["message"] if self.groq else data["message"]
        calls = []
        for i, tc in enumerate(msg.get("tool_calls") or []):
            fn = tc["function"]
            args = fn["arguments"]
            calls.append({"id": tc.get("id") or f"call_{i}", "name": fn["name"],
                          "args": json.loads(args) if isinstance(args, str) else args})
        return {"role": "assistant", "content": msg.get("content") or "", "tool_calls": calls}

    @staticmethod
    def usage(data: dict) -> dict:
        """Token counts: what you pay for (Groq) or what your GPU processed (Ollama)."""
        if "usage" in data:
            return {"prompt": data["usage"]["prompt_tokens"], "output": data["usage"]["completion_tokens"]}
        return {"prompt": data.get("prompt_eval_count", 0), "output": data.get("eval_count", 0)}

    # ---- public API --------------------------------------------------------
    def chat_raw(self, messages, **kw) -> dict:
        r = self.http.post(self.path, json=self._payload(messages, **kw))
        r.raise_for_status()
        return r.json()

    def chat(self, messages, **kw) -> dict:
        data = self.chat_raw(messages, **kw)
        return {**self._message(data), "usage": self.usage(data)}

    def stream(self, messages, **kw) -> Iterator[str]:
        """Yield text pieces as they arrive (what makes chat UIs feel fast)."""
        with self.http.stream("POST", self.path, json=self._payload(messages, stream=True, **kw)) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                line = line.removeprefix("data: ").strip()
                if not line or line == "[DONE]":
                    continue
                chunk = json.loads(line)
                piece = (chunk["choices"][0]["delta"].get("content") if self.groq
                         else chunk.get("message", {}).get("content"))
                if piece:
                    yield piece

    def structured(self, messages, schema: dict, **kw) -> dict:
        """Ask for JSON that follows `schema`. Returns the parsed dict."""
        return json.loads(self.chat(messages, schema=schema, **kw)["content"])


def tool_spec(name: str, description: str, parameters: dict) -> dict:
    """The JSON both providers expect when you describe a tool."""
    return {"type": "function", "function": {"name": name, "description": description, "parameters": parameters}}


def run_tool_loop(chat: RawChat, messages: list[dict], tools: list[dict],
                  functions: dict[str, Callable], max_steps: int = 5) -> str:
    """THE agent loop: ask -> if the model wants tools, run them -> send results -> repeat."""
    for _ in range(max_steps):
        reply = chat.chat(messages, tools=tools)
        messages.append({"role": "assistant", "content": reply["content"],
                         **({"tool_calls": [_wire(c, chat.groq) for c in reply["tool_calls"]]}
                            if reply["tool_calls"] else {})})
        if not reply["tool_calls"]:
            return reply["content"]
        for call in reply["tool_calls"]:
            fn = functions.get(call["name"])
            try:
                result = fn(**call["args"]) if fn else {"error": f"unknown tool {call['name']}"}
            except Exception as e:  # noqa: BLE001  tell the model what went wrong, it can fix its call
                result = {"error": str(e)}
            msg = {"role": "tool", "content": json.dumps(result, default=str)}
            if chat.groq:
                msg["tool_call_id"] = call["id"]
            else:
                msg["tool_name"] = call["name"]
            messages.append(msg)
    return "Stopped: too many tool steps."


def _wire(call: dict, groq: bool) -> dict:
    args = json.dumps(call["args"]) if groq else call["args"]
    out = {"function": {"name": call["name"], "arguments": args}}
    if groq:
        out |= {"id": call["id"], "type": "function"}
    return out
