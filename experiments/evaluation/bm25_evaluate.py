"""Evaluate BM25 against manually judged article IDs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

<<<<<<< HEAD
def evaluate(retriever: Any, cases: list[dict[str, Any]], k: int = 5) -> dict[str, float]:
=======
from legalrag.retrieval.bm25 import BM25Searcher


class Retriever(Protocol):
    def search(self, query: str, *, candidate_count: int, top_k: int) -> list[dict[str, Any]]: ...


def evaluate(retriever: Retriever, cases: list[dict[str, Any]], k: int = 5) -> dict[str, float]:
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
    judged = [case for case in cases if case.get("relevant_articles")]
    if not judged:
        return {"queries": 0.0, "recall_at_k": 0.0, "mrr": 0.0}

    hit_at_3 = 0.0
    hit_at_5 = 0.0
    recall_at_k = 0.0
    reciprocal_rank = 0.0
    for case in judged:
        relevant = set(case["relevant_articles"])
        results = retriever.search(case["query"], candidate_count=max(50, k), top_k=k)
        ranked = [
            f"{result['document_id']}-{result['article_number']}"
            for result in results
        ]
        ranks = [rank + 1 for rank, article_id in enumerate(ranked) if article_id in relevant]
        first = min(ranks, default=None)
        hit_at_3 += float(first is not None and first <= 3)
        hit_at_5 += float(first is not None and first <= 5)
        recall_at_k += len(set(ranked[:k]) & relevant) / len(relevant)
        reciprocal_rank += 1.0 / first if first is not None and first <= 3 else 0.0

    count = float(len(judged))
    return {
        "queries": count,
        "hit_at_3": hit_at_3 / count,
        "hit_at_5": hit_at_5 / count,
        "recall_at_k": recall_at_k / count,
        "mrr_at_3": reciprocal_rank / count,
    }


if __name__ == "__main__":
    from legalrag.retrieval.bm25 import BM25Searcher

    root = Path.cwd()
    cases = json.loads((root / "experiments/evaluation/bm25_queries.json").read_text(encoding="utf-8"))
<<<<<<< HEAD
    retriever = BM25Searcher.load(root / "data" / "dense_retrieval" / "bm25_index")
=======
    retriever = BM25Searcher(root)
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
    print(json.dumps(evaluate(retriever, cases), ensure_ascii=False, indent=2))
