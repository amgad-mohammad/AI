import httpx

from rules_assistant.config import get_settings


def main() -> None:
    s = get_settings()

    # 1. Ollama: is it running, and which models does it have?
    try:
        r = httpx.get(f"{s.ollama_url}/api/tags", timeout=5)
        models = [m["name"] for m in r.json()["models"]]
        print("Ollama     : OK")
    except httpx.HTTPError:
        print(f"Ollama     : NOT REACHABLE at {s.ollama_url}")
        return

    # 2. The two models we need
    for name in (s.chat_model, s.embed_model):
        print(f"  model {name:<24}: {'OK' if name in models else 'MISSING -> ollama pull ' + name}")

    # 3. Solr: is it running?
    try:
        r = httpx.get(f"{s.solr_url}/admin/info/system", timeout=5)
        print(f"Solr       : OK ({r.json()['mode']} mode)")
    except httpx.HTTPError:
        print(f"Solr       : NOT REACHABLE at {s.solr_url}")


if __name__ == "__main__":
    main()