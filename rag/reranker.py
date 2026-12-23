"""Compatibility entry point for the standalone reranking demo."""

def rerank(question, documents, top_k=3):
    from experiments.reranker import rerank as run
    return run(question, documents, top_k=top_k)


if __name__ == "__main__":
    from runpy import run_module
    run_module("experiments.reranker", run_name="__main__")
