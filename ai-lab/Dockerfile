FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
WORKDIR /app
# 1) dependencies first (cached unless pyproject.toml / uv.lock change)
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
# 2) our code
COPY src ./src
COPY data ./data
RUN uv sync --frozen --no-dev
RUN python -c "from shop_ai.db import init_db; init_db('/app/data/shop.db')"
ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
CMD ["uvicorn", "shop_ai.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
