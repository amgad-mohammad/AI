"""Chapter 17: run an evaluation as a Langfuse experiment (needs Langfuse keys in .env).

Every question in eval/rag_cases.jsonl is sent through retrieval. The evaluator gives 1 if the right
source file is in the top 3 chunks, else 0. Langfuse stores the run so you can compare runs.
"""

from langfuse import Evaluation, get_client

from shop_ai import observability
from shop_ai.config import ROOT
from shop_ai.evaluation import load_cases
from shop_ai.llm import get_embedder
from shop_ai.rag import ingest, retrieve
from shop_ai.stores import InMemoryStore


def field(item, name):
    """Local items are dicts; items from a Langfuse dataset are objects."""
    return item[name] if isinstance(item, dict) else getattr(item, name)


def main(mode: str = "hybrid") -> None:
    assert observability.langfuse_enabled(), "Put your Langfuse keys in .env first"
    emb, store = get_embedder(), InMemoryStore()
    ingest(store, emb, ROOT / "data" / "kb")

    def task(*, item, **kwargs):
        return [c.source for c in retrieve(store, emb, field(item, "input"), k=3, mode=mode)]

    def source_hit(*, input, output, expected_output, **kwargs):
        return Evaluation(name="source_hit", value=1.0 if expected_output in output else 0.0)

    cases = load_cases(ROOT / "eval" / "rag_cases.jsonl")
    data = [{"input": c["question"], "expected_output": c["source"]} for c in cases]
    result = get_client().run_experiment(name="rag-retrieval", run_name=f"retrieval-{mode}",
                                         data=data, task=task, evaluators=[source_hit])
    print(result.format())
    observability.flush()


if __name__ == "__main__":
    main()
