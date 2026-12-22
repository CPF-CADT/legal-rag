"""Read-only TF-IDF cosine retriever for testing against the BM25 pipeline."""

from __future__ import annotations

import json
import math
import sqlite3
import sys
import threading
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

from legalrag.retrieval.articles import load_articles
from legalrag.retrieval.bm25 import Analyzer
from legalrag.retrieval.config import RetrievalConfig

try:
    from .constants import TFIDF_VERSION
    from .sqlite_index import sha256
except ImportError:  # Allow use after adding this folder directly to sys.path.
    from constants import TFIDF_VERSION
    from sqlite_index import sha256

_SQLITE_TERM_CHUNK = 500


def _chunks(items: Sequence[str], size: int = _SQLITE_TERM_CHUNK) -> Iterable[Sequence[str]]:
    for start in range(0, len(items), size):
        yield items[start : start + size]


class TFIDFRetriever:
    """Search article vectors using cosine similarity over TF-IDF weights."""

    def __init__(
        self,
        project_root: Path,
        config: RetrievalConfig | None = None,
        *,
        title_weight: float | None = None,
        text_weight: float | None = None,
    ) -> None:
        self.config = config or RetrievalConfig(project_root=Path(project_root))
        self._analyzer = Analyzer(project_root=self.config.project_root)
        self._default_field_weights = self._resolve_field_weights(title_weight, text_weight)
        self._connection: sqlite3.Connection | None = None
        self._articles: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

    def __enter__(self) -> TFIDFRetriever:
        self.load()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    @staticmethod
    def _resolve_field_weights(
        title_weight: float | None,
        text_weight: float | None,
    ) -> tuple[float, float] | None:
        if title_weight is None and text_weight is None:
            return None
        if title_weight is None or text_weight is None:
            raise ValueError(
                "Provide both title_weight and text_weight, or omit both for baseline mode."
            )
        if title_weight < 0.0 or text_weight < 0.0:
            raise ValueError("title_weight and text_weight must be non-negative.")
        total = float(title_weight) + float(text_weight)
        if total <= 0.0:
            raise ValueError("title_weight + text_weight must be greater than 0.")
        return (float(title_weight) / total, float(text_weight) / total)

    @staticmethod
    def _in_search_scope(article: dict[str, Any], include_superseded: bool) -> bool:
        return include_superseded or article.get("legal_status") != "superseded"

    def close(self) -> None:
        with self._lock:
            if self._connection is not None:
                self._connection.close()
                self._connection = None

    def load(self) -> None:
        with self._lock:
            if self._connection is not None:
                return
            if not self.config.tfidf_path.exists():
                raise FileNotFoundError(
                    f"TF-IDF index not found: {self.config.tfidf_path}. Run TF-IDF/pipeline.py first."
                )
            uri = f"{self.config.tfidf_path.resolve().as_uri()}?mode=ro"
            connection = sqlite3.connect(uri, uri=True, check_same_thread=False)
            try:
                metadata = dict(connection.execute("SELECT key, value FROM index_metadata"))
                compatible = (
                    metadata.get("tfidf_version") == TFIDF_VERSION
                    and metadata.get("analyzer_config")
                    == json.dumps(self._analyzer.config(), sort_keys=True)
                    and metadata.get("index_unit") == "article"
                )
                current_corpus = (
                    self.config.article_path.exists() and sha256(self.config.article_path)
                )
                if not compatible or metadata.get("articles_sha256") != current_corpus:
                    raise RuntimeError(
                        "TF-IDF index is stale or incompatible; rebuild it from articles.jsonl"
                    )
                self._articles = load_articles(self.config)
            except Exception:
                connection.close()
                raise
            self._connection = connection

    def _score(
        self,
        query: str,
        field_weights: tuple[float, float] | None = None,
    ) -> dict[str, tuple[float, float | None, float | None]]:
        assert self._connection is not None
        counts = Counter(self._analyzer.analyze(query))
        if not counts:
            return {}

        terms = list(counts)
        idf: dict[str, float] = {}
        with self._lock:
            for chunk in _chunks(terms):
                placeholders = ", ".join("?" for _ in chunk)
                rows = self._connection.execute(
                    f"SELECT term, idf FROM terms WHERE term IN ({placeholders})",
                    tuple(chunk),
                ).fetchall()
                for term, value in rows:
                    idf[str(term)] = float(value)

        query_weights = {
            term: (1.0 + math.log(count)) * idf[term]
            for term, count in counts.items()
            if term in idf
        }
        norm = math.sqrt(sum(weight * weight for weight in query_weights.values()))
        if not norm:
            return {}
        query_weights = {term: weight / norm for term, weight in query_weights.items()}
        matched_terms = list(query_weights)

        if field_weights is None:
            scores: dict[str, float] = {}
            with self._lock:
                for chunk in _chunks(matched_terms):
                    placeholders = ", ".join("?" for _ in chunk)
                    rows = self._connection.execute(
                        f"""
                        SELECT documents.article_id, document_terms.term, document_terms.weight
                        FROM document_terms
                        JOIN documents ON documents.row_id = document_terms.row_id
                        WHERE document_terms.term IN ({placeholders})
                        """,
                        tuple(chunk),
                    ).fetchall()
                    for article_id, term, weight in rows:
                        article_key = str(article_id)
                        scores[article_key] = (
                            scores.get(article_key, 0.0)
                            + float(weight) * query_weights[str(term)]
                        )
            return {article_id: (score, None, None) for article_id, score in scores.items()}

        w_title, w_text = field_weights
        title_scores: dict[str, float] = {}
        text_scores: dict[str, float] = {}
        with self._lock:
            for chunk in _chunks(matched_terms):
                placeholders = ", ".join("?" for _ in chunk)
                rows = self._connection.execute(
                    f"""
                    SELECT documents.article_id, field_document_terms.field,
                           field_document_terms.term, field_document_terms.weight
                    FROM field_document_terms
                    JOIN documents ON documents.row_id = field_document_terms.row_id
                    WHERE field_document_terms.term IN ({placeholders})
                    """,
                    tuple(chunk),
                ).fetchall()
                for article_id, field_name, term, weight in rows:
                    article_key = str(article_id)
                    contribution = float(weight) * query_weights[str(term)]
                    if field_name == "title":
                        title_scores[article_key] = (
                            title_scores.get(article_key, 0.0) + contribution
                        )
                    elif field_name == "text":
                        text_scores[article_key] = (
                            text_scores.get(article_key, 0.0) + contribution
                        )

        all_ids = set(title_scores) | set(text_scores)
        weighted_scores: dict[str, tuple[float, float | None, float | None]] = {}
        for article_id in all_ids:
            t_score = title_scores.get(article_id, 0.0)
            b_score = text_scores.get(article_id, 0.0)
            combined = w_title * t_score + w_text * b_score
            if combined > 0.0:
                weighted_scores[article_id] = (combined, t_score, b_score)
        return weighted_scores

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 100,
        top_k: int = 5,
        title_weight: float | None = None,
        text_weight: float | None = None,
        include_superseded: bool = True,
    ) -> list[dict[str, Any]]:
        """Return the top article matches; scores are TF-IDF cosine similarities.

        When both ``title_weight`` and ``text_weight`` are omitted (and no defaults were
        passed to ``__init__``), uses the unweighted combined-field baseline vector.
        When provided, scores articles as a normalized weighted sum of the separate
        title/metadata cosine similarity and body text cosine similarity.
        """
        if top_k < 1 or candidate_count < 1:
            raise ValueError("top_k and candidate_count must be positive")
        field_weights = (
            self._default_field_weights
            if title_weight is None and text_weight is None
            else self._resolve_field_weights(title_weight, text_weight)
        )
        self.load()
        scores = self._score(query, field_weights=field_weights)
        eligible = [
            (article_id, score_tuple)
            for article_id, score_tuple in scores.items()
            if self._in_search_scope(self._articles.get(article_id, {}), include_superseded)
        ]
        limit = max(candidate_count, top_k)
        ranked = sorted(eligible, key=lambda item: (-item[1][0], item[0]))[:limit]
        output = []
        for rank, (article_id, (score, title_score, text_score)) in enumerate(
            ranked[:top_k], start=1
        ):
            article = self._articles.get(article_id, {})
            item: dict[str, Any] = {
                "rank": rank,
                "article_id": article_id,
                "title": article.get("title", ""),
                "article_number": article.get("article_number", ""),
                "chapter_number": article.get("chapter_number", "") or "",
                "chapter_title": article.get("chapter_title", "") or "",
                "document_id": article.get("document_id", ""),
                "answer_context": article.get("text", ""),
                "article_text": article.get("text", ""),
                "best_similarity": score,
                "tfidf_score": score,
                "matched_chunks": [
                    {"chunk_id": article_id, "text": article.get("text", ""), "score": score}
                ],
                "source_url": article.get("source_url", ""),
                "pdf_url": article.get("pdf_url", ""),
                "retrieval_method": "tfidf",
            }
            if title_score is not None and text_score is not None:
                item["title_score"] = title_score
                item["text_score"] = text_score
            output.append(item)
        return output

    def filter_options(self, *, include_superseded: bool = True) -> dict[str, list[str]]:
        self.load()
        articles = [
            article
            for article in self._articles.values()
            if self._in_search_scope(article, include_superseded)
        ]
        return {
            "titles": sorted(
                {str(article.get("title", "")).strip() for article in articles if article.get("title")}
            ),
            "chapters": sorted(
                {
                    str(article.get("chapter_number", "")).strip()
                    for article in articles
                    if article.get("chapter_number")
                }
            ),
            "articles": sorted(
                {
                    str(article.get("article_number", "")).strip()
                    for article in articles
                    if article.get("article_number")
                }
            ),
        }

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        return "\n\n---\n\n".join(
            "\n".join(
                [
                    f"Result {result['rank']}: {result['title']}",
                    f"Article: {result['article_number']}",
                    result["answer_context"],
                ]
            )
            for result in results
        )
