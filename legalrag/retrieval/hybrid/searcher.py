"""Experimental hybrid retrieval over the saved BM25 and FAISS indexes."""

from __future__ import annotations

import logging
from pathlib import Path
import time
from typing import Any

from ..articles import ArticleRetriever, load_articles
from ..bm25 import BM25Searcher
from ..config import RetrievalConfig
from ..dense import LocalDenseIndex
from .fusion import fuse_rankings

timing_logger = logging.getLogger("uvicorn.error")


class HybridSearcher(ArticleRetriever):
    def __init__(self, project_root: Path) -> None:
        self.config = RetrievalConfig(project_root)
        self._bm25 = BM25Searcher(project_root)
        self._dense: LocalDenseIndex | None = None
        self._model: Any | None = None
        self._articles: dict[str, dict[str, Any]] | None = None

    def load(self) -> None:
        if self._dense is not None:
            return
        from sentence_transformers import SentenceTransformer
        import torch

        self._bm25.load()
        dense = LocalDenseIndex(self.config)
        articles = load_articles(self.config)
        if not dense.article_ids.issubset(articles):
            raise ValueError("Dense index contains article IDs absent from articles.jsonl")
        device = "mps" if torch.backends.mps.is_available() else "cpu"
        model = SentenceTransformer(self.config.model_name, device=device)
        self._articles = articles
        self._model = model
        self._dense = dense

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 50,
        top_k: int = 5,
        rrf_k: int = 60,
        include_superseded: bool = False,
    ) -> list[dict[str, Any]]:
        if not query.strip():
            raise ValueError("Query must not be empty")
        if candidate_count < 1 or top_k < 1 or rrf_k < 1:
            raise ValueError("Counts and rrf_k must be positive")
        started = time.perf_counter()
        pool_size = max(candidate_count, top_k)
        bm25_results, dense_results = self.retrieve_rankings(
            query, candidate_count=pool_size, include_superseded=include_superseded
        )
        assert self._articles is not None
        candidates_at = time.perf_counter()
        fused = fuse_rankings(bm25_results, dense_results, top_k=top_k, rrf_k=rrf_k)
        output = [
            {
                **self._articles[item["article_id"]],
                "article_text": self._articles[item["article_id"]]["text"],
                "answer_context": self._articles[item["article_id"]]["text"],
                **item,
            }
            for item in fused
        ]
        timing_logger.info(
            "hybrid_search_timing candidates_ms=%.1f fusion_ms=%.1f total_ms=%.1f "
            "bm25_candidates=%d dense_candidates=%d results=%d",
            (candidates_at - started) * 1000,
            (time.perf_counter() - candidates_at) * 1000,
            (time.perf_counter() - started) * 1000,
            len(bm25_results), len(dense_results), len(output),
        )
        return output

    def retrieve_rankings(
        self, query: str, *, candidate_count: int = 50,
        include_superseded: bool = False,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        """Get article-level candidates before fusion, for search and evaluation."""
        if not query.strip() or candidate_count < 1:
            raise ValueError("Query and candidate_count must be nonempty and positive")
        self.load()
        assert self._dense is not None and self._model is not None and self._articles is not None
        started = time.perf_counter()
        bm25_results = self._bm25.search(
            query, top_k=candidate_count, candidate_count=candidate_count,
            include_superseded=include_superseded,
        )
        bm25_at = time.perf_counter()
        vector = self._dense.encode_query(self._model, query)
        encoded_at = time.perf_counter()
        ranked_dense = self._dense.rank_articles(
            vector, article_count=candidate_count, candidate_count=candidate_count,
            eligible=lambda article_id: (
                article_id in self._articles
                and self._in_search_scope(self._articles[article_id], include_superseded)
            ),
        )
        faiss_at = time.perf_counter()
        dense_results = []
        for article_id, grouped in ranked_dense:
            matches = sorted(grouped["matches"], key=lambda match: match["distance"])
            dense_results.append({
                "article_id": article_id,
                "best_similarity": matches[0]["similarity"],
                "matched_chunks": matches[:2],
            })
        timing_logger.info(
            "hybrid_candidates_timing bm25_ms=%.1f encode_ms=%.1f faiss_ms=%.1f "
            "group_ms=%.1f total_ms=%.1f",
            (bm25_at - started) * 1000,
            (encoded_at - bm25_at) * 1000,
            (faiss_at - encoded_at) * 1000,
            (time.perf_counter() - faiss_at) * 1000,
            (time.perf_counter() - started) * 1000,
        )
        return bm25_results, dense_results
