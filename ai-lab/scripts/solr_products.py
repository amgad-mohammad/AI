"""Chapter 11: put the shop's products into Solr and search them.

Needs:  docker compose up -d   and   docker exec shop-solr solr create -c shop_products
Run:    uv run python scripts/solr_products.py "laptop bag"
"""

import sys

import httpx

from shop_ai.config import get_settings
from shop_ai.db import connect, query
from shop_ai.solr_demo import add_product_fields, index_products, search

CORE = "shop_products"

if __name__ == "__main__":
    s = get_settings()
    text = " ".join(sys.argv[1:]) or "laptop protection"
    with httpx.Client(timeout=30) as http:
        add_product_fields(http, s.solr_url, CORE)
        index_products(http, s.solr_url, CORE, query(connect(s.db_path), "SELECT * FROM products"))
        result = search(http, s.solr_url, CORE, text)
        print(f"{result['response']['numFound']} results for: {text}")
        for d in result["response"]["docs"]:
            print(f"  {d['score']:.2f}  {d['name']}  ({d['category']}, {d['price']} EGP)")
        print("facets:", result["facets"]["by_category"]["buckets"])
