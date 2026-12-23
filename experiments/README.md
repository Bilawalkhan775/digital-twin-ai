# Standalone RAG experiments

These scripts use a small example knowledge base to illustrate embedding similarity, keyword/semantic fusion, and cross-encoder reranking. They are not the application's production retrieval service.

Run individually from the repository root after installing the Python dependencies:

```bash
python -m experiments.embeddings
python -m experiments.hybrid_search
python -m experiments.reranker
```

These scripts may download pretrained model weights. The old `python -m rag.embeddings`, `python -m rag.hybrid_search` and `python -m rag.reranker` commands remain compatible via lightweight entry points. Production retrieval continues to use `rag.retriever.HybridRetriever`.

The separate claim/faithfulness evaluation modules remain in `rag/` because existing evaluation scripts import them; they are not invoked by the default answer-generation pipeline.
