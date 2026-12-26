from shop_ai.config import Settings
from shop_ai.solr import SolrClient
from shop_ai.stores import InMemoryStore
from shop_ai.wiring import make_store
from tests.fakes import FakeEmbedder


def test_memory_backend_is_filled():
    store = make_store(Settings(rag_backend="memory"), FakeEmbedder())
    assert isinstance(store, InMemoryStore) and len(store.chunks) == 21


def test_solr_backend():
    store = make_store(Settings(rag_backend="solr", solr_core="x"), FakeEmbedder())
    assert isinstance(store, SolrClient) and store.core == "x"


def test_settings_reject_bad_provider():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(llm_provider="banana")
