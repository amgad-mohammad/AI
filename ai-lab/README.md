# ai-lab - code for "AI Developer Workshop"

A runnable AI assistant for a small shop (SQLite + Apache Solr + Ollama/Groq + LangGraph).

## Quick start

```bash
# 1. tools: uv (https://docs.astral.sh/uv/), Docker, Ollama (https://ollama.com)
uv sync
cp .env.example .env

# 2. models (about 6 GB download)
ollama pull qwen3:8b
ollama pull qwen3-embedding:0.6b

# 3. data
uv run python scripts/init_db.py

# 4. check everything works offline (no LLM needed)
uv run pytest -q

# 5. try it
uv run python examples/ch05_first_call.py
uv run python scripts/chat_cli.py
uv run uvicorn shop_ai.api.main:app --reload     # http://127.0.0.1:8000/docs
```

Solr (Chapters 11-13): `docker compose up -d` then `uv run python scripts/solr_setup.py`.

Use Groq instead of Ollama for chat: set `LLM_PROVIDER=groq` and `GROQ_API_KEY=...` in `.env`.
Embeddings always use Ollama.

## Map

| Chapter | Files |
|---|---|
| 2 Workspace | `pyproject.toml`, `.env.example`, `src/shop_ai/config.py` |
| 4 FastAPI | `src/shop_ai/api/` |
| 5-8 LLM basics | `raw.py`, `schemas.py`, `tools.py`, `examples/ch05..ch08` |
| 9 Text-to-SQL | `text2sql.py` |
| 10-13 Search and RAG | `chunking.py`, `stores.py`, `solr.py`, `rag.py` |
| 14-15 LangChain/LangGraph | `lc_agent.py`, `graph.py` |
| 16 MCP | `mcp_server.py`, `mcp_bridge.py` |
| 17 Langfuse | `observability.py` |
| 19 Security and eval | `security.py`, `evaluation.py`, `eval/` |

Parts that talk to a real Ollama, Groq, Solr or Langfuse server are NOT covered by the offline tests.
Everything else is (`uv run pytest -q`).
