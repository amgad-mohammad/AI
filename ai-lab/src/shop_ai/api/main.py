"""Entry point for uvicorn:   uv run uvicorn shop_ai.api.main:app --reload"""

from shop_ai.api.app import create_app

app = create_app()
