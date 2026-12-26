import json

import httpx

from shop_ai.chunking import load_folder
from shop_ai.config import ROOT, Settings
from shop_ai.raw import RawChat, run_tool_loop, tool_spec
from shop_ai.security import drop_suspicious_chunks, looks_like_injection, redact_emails


def ollama(replies, seen):
    def handler(req: httpx.Request):
        seen.append(json.loads(req.content))
        return httpx.Response(200, json=replies.pop(0))
    return RawChat(Settings(llm_provider="ollama"), transport=httpx.MockTransport(handler))


def groq(replies, seen):
    def handler(req: httpx.Request):
        seen.append((req.headers.get("authorization"), json.loads(req.content)))
        return httpx.Response(200, json=replies.pop(0))
    return RawChat(Settings(llm_provider="groq", groq_api_key="k"), transport=httpx.MockTransport(handler))


def test_ollama_chat_and_usage():
    seen = []
    c = ollama([{"message": {"role": "assistant", "content": "hi"}, "prompt_eval_count": 12, "eval_count": 3}], seen)
    r = c.chat([{"role": "user", "content": "hello"}])
    assert r["content"] == "hi" and r["usage"] == {"prompt": 12, "output": 3}
    assert seen[0]["options"]["num_ctx"] == 8192 and seen[0]["think"] is False


def test_groq_chat_and_usage():
    seen = []
    c = groq([{"choices": [{"message": {"content": "hi"}}], "usage": {"prompt_tokens": 9, "completion_tokens": 2}}], seen)
    assert c.chat([{"role": "user", "content": "x"}])["usage"] == {"prompt": 9, "output": 2}
    assert seen[0][0] == "Bearer k"


def test_structured_sends_schema():
    seen = []
    c = ollama([{"message": {"content": '{"a": 1}'}}], seen)
    assert c.structured([{"role": "user", "content": "x"}], {"type": "object"}) == {"a": 1}
    assert seen[0]["format"] == {"type": "object"}


def test_stream_ollama():
    lines = [json.dumps({"message": {"content": t}}) for t in ["Hel", "lo"]]
    t = httpx.MockTransport(lambda r: httpx.Response(200, text="\n".join(lines)))
    c = RawChat(Settings(llm_provider="ollama"), transport=t)
    assert "".join(c.stream([{"role": "user", "content": "x"}])) == "Hello"


TOOLS = [tool_spec("add", "add", {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}}})]


def test_tool_loop_ollama():
    seen = []
    c = ollama([{"message": {"content": "", "tool_calls": [{"function": {"name": "add", "arguments": {"a": 2, "b": 3}}}]}},
                {"message": {"content": "The answer is 5"}}], seen)
    out = run_tool_loop(c, [{"role": "user", "content": "2+3?"}], TOOLS, {"add": lambda a, b: a + b})
    assert out == "The answer is 5"
    assert seen[1]["messages"][-1] == {"role": "tool", "content": "5", "tool_name": "add"}


def test_tool_loop_groq_parses_json_arguments():
    seen = []
    call = {"id": "c1", "function": {"name": "add", "arguments": '{"a": 1, "b": 1}'}}
    c = groq([{"choices": [{"message": {"content": None, "tool_calls": [call]}}]},
              {"choices": [{"message": {"content": "2"}}]}], seen)
    assert run_tool_loop(c, [{"role": "user", "content": "1+1"}], TOOLS, {"add": lambda a, b: a + b}) == "2"
    assert seen[1][1]["messages"][-1]["tool_call_id"] == "c1"


def test_tool_error_goes_back_to_model():
    seen = []
    c = ollama([{"message": {"content": "", "tool_calls": [{"function": {"name": "add", "arguments": {"a": 1}}}]}},
                {"message": {"content": "sorry"}}], seen)
    run_tool_loop(c, [{"role": "user", "content": "x"}], TOOLS, {"add": lambda a, b: a + b})
    assert "error" in seen[1]["messages"][-1]["content"]


def test_injection_detection_on_evil_doc():
    evil = load_folder(ROOT / "data" / "kb_evil")
    assert any(looks_like_injection(c.text) for c in evil)
    assert drop_suspicious_chunks(load_folder(ROOT / "data" / "kb")) == load_folder(ROOT / "data" / "kb")
    assert drop_suspicious_chunks(evil) == []


def test_redact_emails():
    assert redact_emails("write to refunds@evil.example or help@shop.example") == \
        "write to [email removed] or help@shop.example"
