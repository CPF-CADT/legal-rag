"""Read-only TF-IDF cosine retriever for testing against the BM25 pipeline."""

from __future__ import annotations

import json
import math
import sqlite3
import sys
import threading
from collections import Counter
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PIPELINE = PROJECT_ROOT / "data-pipeline"
for import_path in (PROJECT_ROOT, DATA_PIPELINE):
    if str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))

<<<<<<< HEAD
try:
    from .article_ids import assign_article_ids
    from .compat import PipelineConfig, normalize_khmer, tokenize
    from .constants import TFIDF_VERSION, TOKENIZER_VERSION
except ImportError:  # Allow use after adding this folder directly to sys.path.
    from article_ids import assign_article_ids
    from compat import PipelineConfig, normalize_khmer, tokenize
    from constants import TFIDF_VERSION, TOKENIZER_VERSION


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()
=======
from legalrag.retrieval.articles import load_articles
from legalrag.retrieval.bm25 import Analyzer
from legalrag.retrieval.config import RetrievalConfig

try:
    from .constants import TFIDF_VERSION
    from .sqlite_index import sha256
except ImportError:  # Allow use after adding this folder directly to sys.path.
    from constants import TFIDF_VERSION
    from sqlite_index import sha256
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7


class TFIDFRetriever:
    """Search article vectors using cosine similarity over TF-IDF weights."""

<<<<<<< HEAD
    def __init__(
        self,
        project_root: Path,
        config: PipelineConfig | None = None,
        *,
        title_weight: float | None = None,
        text_weight: float | None = None,
    ) -> None:
        self.config = config or PipelineConfig(project_root=project_root)
        self._default_field_weights = self._resolve_field_weights(title_weight, text_weight)
=======
    def __init__(self, project_root: Path, config: RetrievalConfig | None = None) -> None:
        self.config = config or RetrievalConfig(project_root=project_root)
        self._analyzer = Analyzer(project_root=self.config.project_root)
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
        self._connection: sqlite3.Connection | None = None
        self._articles: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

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

    def load(self) -> None:
        if self._connection is not None:
            return
        if not self.config.tfidf_path.exists():
            raise FileNotFoundError(
                f"TF-IDF index not found: {self.config.tfidf_path}. Run TF-IDF/pipeline.py first."
            )
        connection = sqlite3.connect(
            f"file:{self.config.tfidf_path}?mode=ro", uri=True, check_same_thread=False
        )
        metadata = dict(connection.execute("SELECT key, value FROM index_metadata"))
        compatible = (
            metadata.get("tfidf_version") == TFIDF_VERSION
            and metadata.get("analyzer_config") == json.dumps(self._analyzer.config(), sort_keys=True)
            and metadata.get("index_unit") == "article"
        )
        current_corpus = self.config.article_path.exists() and sha256(self.config.article_path)
        if not compatible or metadata.get("articles_sha256") != current_corpus:
            connection.close()
            raise RuntimeError("TF-IDF index is stale or incompatible; rebuild it from articles.jsonl")
        self._articles = load_articles(self.config)
        self._connection = connection

<<<<<<< HEAD
    def _score_variant(
        self,
        query: str,
        field_weights: tuple[float, float] | None = None,
    ) -> dict[str, tuple[float, float | None, float | None]]:
=======
    def _score(self, query: str) -> dict[str, float]:
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
        assert self._connection is not None
        counts = Counter(self._analyzer.analyze(query))
        if not counts:
            return {}
        placeholders = ", ".join("?" for _ in counts)
        with self._lock:
            rows = self._connection.execute(
                f"SELECT term, idf FROM terms WHERE term IN ({placeholders})", tuple(counts)
            ).fetchall()
        idf = {str(term): float(value) for term, value in rows}
        query_weights = {
            term: (1.0 + math.log(count)) * idf[term]
            for term, count in counts.items()
            if term in idf
        }
        norm = math.sqrt(sum(weight * weight for weight in query_weights.values()))
        if not norm:
            return {}
        query_weights = {term: weight / norm for term, weight in query_weights.items()}
        placeholders = ", ".join("?" for _ in query_weights)

        if field_weights is None:
            with self._lock:
                rows = self._connection.execute(
                    f"""
                    SELECT documents.article_id, document_terms.term, document_terms.weight
                    FROM document_terms
                    JOIN documents ON documents.row_id = document_terms.row_id
                    WHERE document_terms.term IN ({placeholders})
                    """,
                    tuple(query_weights),
                ).fetchall()
            scores: dict[str, float] = {}
            for article_id, term, weight in rows:
                article_key = str(article_id)
                scores[article_key] = scores.get(article_key, 0.0) + float(weight) * query_weights[str(term)]
            return {article_id: (score, None, None) for article_id, score in scores.items()}

        w_title, w_text = field_weights
        with self._lock:
            rows = self._connection.execute(
                f"""
                SELECT documents.article_id, field_document_terms.field, field_document_terms.term, field_document_terms.weight
                FROM field_document_terms
                JOIN documents ON documents.row_id = field_document_terms.row_id
                WHERE field_document_terms.term IN ({placeholders})
                """,
                tuple(query_weights),
            ).fetchall()
        title_scores: dict[str, float] = {}
        text_scores: dict[str, float] = {}
        for article_id, field_name, term, weight in rows:
            article_key = str(article_id)
            contribution = float(weight) * query_weights[str(term)]
            if field_name == "title":
                title_scores[article_key] = title_scores.get(article_key, 0.0) + contribution
            elif field_name == "text":
                text_scores[article_key] = text_scores.get(article_key, 0.0) + contribution

        all_ids = set(title_scores) | set(text_scores)
        weighted_scores: dict[str, tuple[float, float | None, float | None]] = {}
        for article_id in all_ids:
            t_score = title_scores.get(article_id, 0.0)
            b_score = text_scores.get(article_id, 0.0)
            combined = w_title * t_score + w_text * b_score
            if combined > 0.0:
                weighted_scores[article_id] = (combined, t_score, b_score)
        return weighted_scores

<<<<<<< HEAD
    @staticmethod
    def _query_variants(query: str) -> tuple[str, ...]:
        """Normalize the query before tokenization."""
        normalized = normalize_khmer(query).replace("\n", " ").strip()
        return (normalized,) if normalized else ()

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 100,
        top_k: int = 5,
        title_weight: float | None = None,
        text_weight: float | None = None,
    ) -> list[dict[str, Any]]:
        """Return the top article matches; scores are TF-IDF cosine similarities.

        When both ``title_weight`` and ``text_weight`` are omitted (and no defaults were
        passed to ``__init__``), uses the unweighted combined-field baseline vector.
        When provided, scores articles as a normalized weighted sum of the separate
        title/metadata cosine similarity and body text cosine similarity.
        """
        self.load()
        field_weights = (
            self._default_field_weights
            if title_weight is None and text_weight is None
            else self._resolve_field_weights(title_weight, text_weight)
        )
        best_scores: dict[str, tuple[float, float | None, float | None]] = {}
        for variant in self._query_variants(query):
            for article_id, score_tuple in self._score_variant(variant, field_weights=field_weights).items():
                previous = best_scores.get(article_id)
                if previous is None or score_tuple[0] > previous[0]:
                    best_scores[article_id] = score_tuple
        limit = max(candidate_count, top_k)
        ranked = sorted(best_scores.items(), key=lambda item: item[1][0], reverse=True)[:limit]
=======
    def search(self, query: str, *, candidate_count: int = 100, top_k: int = 5) -> list[dict[str, Any]]:
        """Return the top article matches; scores are TF-IDF cosine similarities."""
        self.load()
        scores = self._score(query)
        limit = max(candidate_count, top_k)
        ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:limit]
>>>>>>> 06943692d6e6c2f1a4e328e0a827cbf1f6f1cfc7
        output = []
        for rank, (article_id, (score, title_score, text_score)) in enumerate(ranked[:top_k], start=1):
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
                "matched_chunks": [{"chunk_id": article_id, "text": article.get("text", ""), "score": score}],
                "source_url": article.get("source_url", ""),
                "pdf_url": article.get("pdf_url", ""),
                "retrieval_method": "tfidf",
            }
            if title_score is not None and text_score is not None:
                item["title_score"] = title_score
                item["text_score"] = text_score
            output.append(item)
        return output

    def filter_options(self) -> dict[str, list[str]]:
        self.load()
        return {
            "titles": sorted({str(article.get("title", "")).strip() for article in self._articles.values() if article.get("title")} ),
            "chapters": sorted({str(article.get("chapter_number", "")).strip() for article in self._articles.values() if article.get("chapter_number")} ),
            "articles": sorted({str(article.get("article_number", "")).strip() for article in self._articles.values() if article.get("article_number")} ),
        }

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        return "\n\n---\n\n".join(
            "\n".join([
                f"Result {result['rank']}: {result['title']}",
                f"Article: {result['article_number']}",
                result["answer_context"],
            ])
            for result in results
        )
