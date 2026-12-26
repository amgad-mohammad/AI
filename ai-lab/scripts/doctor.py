"""Check your machine.   Run: uv run python scripts/doctor.py"""

import shutil
import sys

import httpx

from shop_ai.config import get_settings

OK, BAD = "[ ok ]", "[FAIL]"


def check(name: str, ok: bool, hint: str = "") -> bool:
    print(f"{OK if ok else BAD} {name}" + ("" if ok else f"   -> {hint}"))
    return ok


def get_json(url: str):
    try:
        r = httpx.get(url, timeout=3)
        return r.json() if r.status_code == 200 else None
    except (httpx.HTTPError, ValueError):
        return None


if __name__ == "__main__":
    s = get_settings()
    results = [check("Python >= 3.12", sys.version_info >= (3, 12), "run: uv python install 3.13"),
               check("database file", s.db_path.exists(), "run: uv run python scripts/init_db.py")]
    tags = get_json(f"{s.ollama_base_url}/api/tags")
    results.append(check("Ollama is running", tags is not None, "install from ollama.com, then: ollama serve"))
    have = {m["name"] for m in (tags or {}).get("models", [])}
    for model in (s.ollama_chat_model, s.ollama_embed_model):
        found = any(h == model or h.startswith(model + ":") or h.split(":")[0] == model for h in have)
        results.append(check(f"model {model}", found, f"run: ollama pull {model}"))
    results.append(check("docker installed", shutil.which("docker") is not None, "install Docker Engine"))
    solr_up = get_json(f"{s.solr_url}/admin/info/system") is not None
    print(f"{OK if solr_up else '[ -- ]'} Solr reachable at {s.solr_url}" + ("" if solr_up else "   (only needed from Chapter 11)"))
    if s.llm_provider == "groq":
        results.append(check("GROQ_API_KEY set", bool(s.groq_api_key), "add it to .env"))
    print("\nAll good." if all(results) else "\nFix the FAIL lines above, then run again.")
