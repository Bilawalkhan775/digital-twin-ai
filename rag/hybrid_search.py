"""Compatibility entry point for the standalone hybrid retrieval demo."""

def hybrid_search(question, top_k=3):
    from experiments.hybrid_search import hybrid_search as run
    return run(question, top_k=top_k)


if __name__ == "__main__":
    from runpy import run_module
    run_module("experiments.hybrid_search", run_name="__main__")
