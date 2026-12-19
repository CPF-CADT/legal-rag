# Hybrid retrieval experiment

The reusable search implementation lives in `legalrag/retrieval/hybrid`.
These notebooks call it for search examples and evaluation. It combines the
saved article-level BM25 ranking with the saved FAISS chunk index. FAISS chunk
hits are grouped by article before Reciprocal Rank Fusion (RRF). No third
index is built.

## Inputs

- `data/articles.jsonl` and `data/queries_matched_46.jsonl`
- `data/bm25/manifest.json` from `data-pipeline/bm25/build_bm25_index.ipynb`
- `data/dense_retrieval/faiss/manifest.json` from
  `data-pipeline/dense_retrieval/dense_text_embedding.ipynb`
- The configured `BAAI/bge-m3` model weights

## Run

From the repository root, start Jupyter with the project virtual environment.
Run `search_hybrid.ipynb` for example searches, then
`evaluate_hybrid_retrieval.ipynb` to compare all three methods on the same
judgments. Evaluation writes `data/hybrid_retrieval/evaluation_results.json`.

Both BM25 and dense retrieve 50 articles per query by default. RRF adds
`1 / (60 + rank)` for each backend where an article appears. The hybrid list
contains each article once. Raw BM25 and cosine scores are included for
inspection but are not added together. The dense side uses FAISS rankings
without cross-encoder reranking, so evaluation isolates the effect of fusion.

`hybrid_score` is a ranking value, not a calibrated probability or cosine
similarity. Compare `recall_at_20`, `ndcg_at_5`, and the per-query article IDs
in the evaluation report before selecting hybrid as the default.

To use it directly in Python:

```python
from pathlib import Path
from legalrag.retrieval.hybrid import HybridSearcher

searcher = HybridSearcher(Path.cwd())
results = searcher.search("ទោសលួច", top_k=5)
```

The web app and Telegram bot can select it with `RETRIEVAL_BACKEND=hybrid`.
