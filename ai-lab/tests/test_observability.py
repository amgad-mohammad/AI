from shop_ai import observability


def test_disabled_without_keys(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    monkeypatch.setattr(observability, "load_dotenv", lambda *a, **k: None)
    assert observability.callbacks() == []
    with observability.trace_scope(session_id="s"):
        pass
