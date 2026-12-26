import pytest

from shop_ai.config import ROOT
from shop_ai.db import connect


@pytest.fixture
def conn(tmp_path):
    from shop_ai.db import init_db

    path = tmp_path / "shop.db"
    init_db(path, ROOT / "data" / "shop.sql")
    c = connect(path)
    yield c
    c.close()


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    from shop_ai.config import get_settings
    from shop_ai.db import init_db

    path = tmp_path / "shop.db"
    init_db(path, ROOT / "data" / "shop.sql")
    monkeypatch.setenv("DB_PATH", str(path))
    get_settings.cache_clear()
    yield path
    get_settings.cache_clear()
