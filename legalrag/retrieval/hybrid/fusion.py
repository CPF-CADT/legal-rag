"""Combine article rankings without mixing BM25 and cosine score scales."""

from __future__ import annotations

from typing import Any


def fuse_rankings(
    bm25_results: list[dict[str, Any]],
    dense_results: list[dict[str, Any]],
    *,
    top_k: int = 5,
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    """Return distinct articles ranked by reciprocal rank fusion."""
    if top_k < 1 or rrf_k < 1:
        raise ValueError("top_k and rrf_k must be positive")

    combined: dict[str, dict[str, Any]] = {}
    for name, results in (("bm25", bm25_results), ("dense", dense_results)):
        seen: set[str] = set()
        for rank, result in enumerate(results, start=1):
            article_id = str(result["article_id"])
            if article_id in seen:
                raise ValueError(f"Duplicate article_id in {name} results: {article_id}")
            seen.add(article_id)
            entry = combined.setdefault(article_id, {
                "article_id": article_id,
                "hybrid_score": 0.0,
                "bm25_rank": None,
                "bm25_score": None,
                "dense_rank": None,
                "best_similarity": None,
                "matched_chunks": [],
            })
            entry["hybrid_score"] += 1.0 / (rrf_k + rank)
            entry[f"{name}_rank"] = rank
            if name == "bm25":
                entry["bm25_score"] = result.get("bm25_score")
            else:
                entry["best_similarity"] = result.get("best_similarity")
                entry["matched_chunks"] = result.get("matched_chunks", [])

    ordered = sorted(
        combined.values(),
        key=lambda item: (-item["hybrid_score"], item["article_id"]),
    )[:top_k]
    return [{**item, "rank": rank} for rank, item in enumerate(ordered, start=1)]
