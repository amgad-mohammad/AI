"""Chapter 11: index the products table into Solr, step by step, with plain HTTP calls."""

import httpx

PRODUCT_FIELDS = [
    {"name": "name", "type": "text_general", "stored": True},
    {"name": "category", "type": "string", "stored": True, "docValues": True},
    {"name": "price", "type": "pfloat", "stored": True, "docValues": True},
    {"name": "description", "type": "text_general", "stored": True},
]


def add_product_fields(http: httpx.Client, base: str, core: str) -> None:
    """Schema API: tell Solr what each field is. (Run once per core.)"""
    have = {f["name"] for f in http.get(f"{base}/{core}/schema/fields").json()["fields"]}
    for field in PRODUCT_FIELDS:
        if field["name"] not in have:
            http.post(f"{base}/{core}/schema", json={"add-field": field}).raise_for_status()


def to_docs(rows: list[dict]) -> list[dict]:
    """SQL rows -> Solr documents. The `id` must be a string."""
    return [{"id": str(r["id"]), "name": r["name"], "category": r["category"],
             "price": r["price"], "description": r["description"]} for r in rows]


def index_products(http: httpx.Client, base: str, core: str, rows: list[dict]) -> None:
    r = http.post(f"{base}/{core}/update", params={"commit": "true"}, json=to_docs(rows))
    r.raise_for_status()


def search(http: httpx.Client, base: str, core: str, text: str, *, category: str | None = None,
           max_price: float | None = None, rows: int = 5) -> dict:
    """Keyword search + filters + facets in ONE request (JSON Request API)."""
    filters = []
    if category:
        filters.append(f'category:"{category}"')
    if max_price is not None:
        filters.append(f"price:[* TO {max_price}]")
    body = {
        "query": text, "limit": rows, "filter": filters,
        "fields": "id,name,category,price,score",
        "params": {"defType": "edismax", "qf": "name^3 description", "hl": "true", "hl.fl": "description"},
        "facet": {"by_category": {"type": "terms", "field": "category"}},
    }
    r = http.post(f"{base}/{core}/query", json=body)
    r.raise_for_status()
    return r.json()
