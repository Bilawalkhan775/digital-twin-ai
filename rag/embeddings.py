"""Compatibility entry point; demo implementation lives in experiments."""

if __name__ == "__main__":
    from runpy import run_module
    run_module("experiments.embeddings", run_name="__main__")
