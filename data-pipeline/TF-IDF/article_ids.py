"""Reuse canonical article IDs so TF-IDF and BM25 evaluations are comparable."""

from bm25.article_ids import assign_article_ids

__all__ = ["assign_article_ids"]
