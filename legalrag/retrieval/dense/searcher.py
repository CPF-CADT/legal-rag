"""Online dense retriever with optional cross-encoder reranking.

This module loads an already-built local FAISS index. It does not process
OCR files, create chunks, or rebuild the index during a user request.
"""

from __future__ import annotations

from datetime import date
import logging
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from ..articles import ArticleRetriever, load_articles
from ..config import RetrievalConfig
from .text_preprocessing import normalize_text
from .index import LocalDenseIndex

timing_logger = logging.getLogger("uvicorn.error")


class DenseRetriever(ArticleRetriever):
    """Retrieve complete legal articles from the persisted BGE-M3 index."""

    def __init__(
        self,
        project_root: Path,
        config: RetrievalConfig | None = None,
    ) -> None:
        self.config = config or RetrievalConfig(project_root=project_root)
        self._index: LocalDenseIndex | None = None
        self._model: Any | None = None
        self._reranker: Any | None = None
        self._articles: dict[str, dict[str, Any]] | None = None
        self._load_lock = threading.Lock()
        self.recency_similarity_threshold = 0.01

    def _load(self) -> None:
        if self._index is not None:
            return
        with self._load_lock:
            if self._index is not None:
                return

            from sentence_transformers import SentenceTransformer
            import torch

            if not self.config.article_path.exists():
                raise FileNotFoundError(
                    f"Article metadata not found: {self.config.article_path}. "
                    "Run data-pipeline/data-preprocess/01_text_preprocessing.ipynb first."
                )

            index = LocalDenseIndex(self.config)
            device = "mps" if torch.backends.mps.is_available() else "cpu"
            model = SentenceTransformer(self.config.model_name, device=device)
            articles = self._load_articles()
            reranker = None
            if self.config.rerank_enabled:
                from sentence_transformers import CrossEncoder

                reranker = CrossEncoder(
                    self.config.reranker_model,
                    device=device,
                    max_length=self.config.reranker_max_length,
                )

            self._model = model
            self._articles = articles
            self._reranker = reranker
            # Publish the ready index after all components have loaded.
            self._index = index

    def load(self) -> None:
        """Load model weights, the index, and article metadata into memory."""
        self._load()

    def _load_articles(self) -> dict[str, dict[str, Any]]:
        return load_articles(self.config)

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 50,
        rerank_article_count: int = 20,
        top_k: int = 5,
        include_superseded: bool = False,
        on_candidates: Callable[[list[str]], None] | None = None,
    ) -> list[dict[str, Any]]:
        """Find article candidates through chunks and rerank their complete text.

        candidate_count sets the initial chunk fetch size. Fetch more chunks
        when needed to find rerank_article_count distinct indexed articles.
        Long articles are scored in overlapping windows using their best score.
        Use include_superseded for historical research. on_candidates receives
        the article IDs selected for reranking, in dense similarity order.
        """
        self._load()
        if self._model is None or self._index is None:
            raise RuntimeError("Dense retriever did not finish loading")
        if not query or not query.strip():
            raise ValueError("Query must not be empty")
        if top_k < 1 or candidate_count < 1 or rerank_article_count < 1:
            raise ValueError("Counts must be positive")
        rerank_article_count = max(rerank_article_count, top_k)

        started = time.perf_counter()
        query_vector = self._index.encode_query(self._model, query)
        encoded_at = time.perf_counter()
        articles = self._articles or {}

        def eligible(article_id: str) -> bool:
            article = articles.get(article_id)
            return article is not None and self._in_search_scope(article, include_superseded)

        ranked = self._index.rank_articles(
            query_vector, article_count=rerank_article_count,
            candidate_count=candidate_count, eligible=eligible,
        )
        ranked_at = time.perf_counter()
        rerank_prepare_ms = 0.0
        rerank_predict_ms = 0.0
        if on_candidates is not None:
            on_candidates([article_id for article_id, _ in ranked[:rerank_article_count]])
        tokenizer = self._reranker.tokenizer if self._reranker is not None and ranked else None
        cleaned_query = normalize_text(query) if tokenizer is not None else ""
        passage_budget = 0
        if tokenizer is not None:
            query_length = len(tokenizer.encode(cleaned_query, add_special_tokens=False, verbose=False))
            passage_budget = self.config.reranker_max_length - query_length - tokenizer.num_special_tokens_to_add(pair=True)
        # Keep dense results when the query leaves too little room for article text.
        if self._reranker is not None and tokenizer is not None and passage_budget >= 2:
            ranked = ranked[:rerank_article_count]
            pairs, article_ids = [], []
            for article_id, grouped in ranked:
                article = (self._articles or {})[article_id]
                text = f"{article.get('title', '')} | {article.get('article_number', '')}\n{article.get('text', '')}"
                # Overflow windows cover the complete article, including its ending.
                encoded = tokenizer(
                    cleaned_query, text, max_length=self.config.reranker_max_length,
                    truncation="only_second", stride=min(128, passage_budget // 4),
                    return_overflowing_tokens=True, return_offsets_mapping=True,
                )
                for window_index, offsets in enumerate(encoded["offset_mapping"]):
                    article_offsets = [
                        offset for offset, sequence in zip(offsets, encoded.sequence_ids(window_index))
                        if sequence == 1 and offset[1] > offset[0]
                    ]
                    if article_offsets:
                        pairs.append((cleaned_query, text[article_offsets[0][0]:article_offsets[-1][1]]))
                        article_ids.append(article_id)
            prepared_at = time.perf_counter()
            scores = self._reranker.predict(
                pairs, batch_size=self.config.reranker_batch_size, show_progress_bar=False,
            )
            rerank_prepare_ms = (prepared_at - ranked_at) * 1000
            rerank_predict_ms = (time.perf_counter() - prepared_at) * 1000
            article_scores = {}
            for article_id, score in zip(article_ids, scores):
                article_scores[article_id] = max(article_scores.get(article_id, float("-inf")), float(score))
            for article_id, grouped in ranked:
                grouped["reranker_score"] = article_scores[article_id]
            ranked.sort(key=lambda item: item[1]["reranker_score"], reverse=True)
        else:
            ranked = self._apply_recency_tiebreaker(ranked)
        output: list[dict[str, Any]] = []
        for rank, (article_id, grouped) in enumerate(ranked[:top_k], start=1):
            article = (self._articles or {}).get(article_id, {})
            matches = sorted(grouped["matches"], key=lambda match: match["distance"])
            best_similarity = max(match["similarity"] for match in matches)
            output.append(
                {
                    "rank": rank,
                    "article_id": article_id,
                    "title": article.get("title", ""),
                    "article_number": article.get("article_number", ""),
                    "chapter_number": article.get("chapter_number", "") or "",
                    "chapter_title": article.get("chapter_title", "") or "",
                    "document_id": article.get("document_id", ""),
                    "publication_date": article.get("publication_date", ""),
                    "answer_context": article.get("text", ""),
                    "article_text": article.get("text", ""),
                    "best_similarity": best_similarity,
                    "reranker_score": grouped.get("reranker_score"),
                    "matched_chunks": matches[:2],
                    "source_url": article.get("source_url", ""),
                    "pdf_url": article.get("pdf_url", ""),
                }
            )
        timing_logger.info(
            "dense_search_timing encode_ms=%.1f faiss_ms=%.1f rerank_prepare_ms=%.1f "
            "rerank_predict_ms=%.1f total_ms=%.1f candidates=%d results=%d",
            (encoded_at - started) * 1000,
            (ranked_at - encoded_at) * 1000,
            rerank_prepare_ms,
            rerank_predict_ms,
            (time.perf_counter() - started) * 1000,
            len(ranked),
            len(output),
        )
        return output

    @staticmethod
    def _publication_date(article: dict[str, Any]) -> date | None:
        value = str(article.get("publication_date", "") or "").strip()
        for fmt, length in (("%Y-%m-%d", 10), ("%Y-%m", 7), ("%Y", 4)):
            try:
                from datetime import datetime
                return datetime.strptime(value[:length], fmt).date()
            except ValueError:
                continue
        return None

    def _apply_recency_tiebreaker(self, ranked: list[tuple[str, dict[str, Any]]]):
        """Prefer newer laws only inside the top semantic-relevance band."""
        if not ranked:
            return ranked
        scored = [
            (article_id, grouped, 1.0 - min(match["distance"] for match in grouped["matches"]),
             self._publication_date((self._articles or {}).get(article_id, {})))
            for article_id, grouped in ranked
        ]
        best_similarity = scored[0][2]
        threshold = best_similarity - self.recency_similarity_threshold
        return [
            (article_id, grouped)
            for article_id, grouped, _similarity, _published in sorted(
                scored,
                key=lambda item: (
                    item[2] < threshold,
                    -(item[3].toordinal() if item[2] >= threshold and item[3] else 0),
                    -item[2],
                ),
            )
        ]
