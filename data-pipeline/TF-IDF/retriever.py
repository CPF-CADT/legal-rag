"""Read-only TF-IDF cosine retriever for testing against the BM25 pipeline."""

from __future__ import annotations

import hashlib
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

from apps.core.retrieval_config import PipelineConfig
from apps.core.shared.normalization import normalize_khmer
from apps.core.shared.query_correction import correct_query
from bm25.tokenizer import tokenize

try:
    from .article_ids import assign_article_ids
    from .constants import TFIDF_VERSION, TOKENIZER_VERSION
except ImportError:  # Allow use after adding this folder directly to sys.path.
    from article_ids import assign_article_ids
    from constants import TFIDF_VERSION, TOKENIZER_VERSION


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class TFIDFRetriever:
    """Search article vectors using cosine similarity over TF-IDF weights."""

    def __init__(self, project_root: Path, config: PipelineConfig | None = None) -> None:
        self.config = config or PipelineConfig(project_root=project_root)
        self._connection: sqlite3.Connection | None = None
        self._articles: dict[str, dict[str, Any]] = {}
        self._lock = threading.RLock()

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
            and metadata.get("tokenizer_version") == TOKENIZER_VERSION
            and metadata.get("index_unit") == "article"
        )
        current_corpus = self.config.article_path.exists() and sha256(self.config.article_path)
        if not compatible or metadata.get("articles_sha256") != current_corpus:
            connection.close()
            raise RuntimeError("TF-IDF index is stale or incompatible; rebuild it from articles.jsonl")
        articles = [
            json.loads(line)
            for line in self.config.article_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self._articles = {
            article_id: article
            for article_id, article in zip(assign_article_ids(articles), articles)
        }
        self._connection = connection

    def _score_variant(self, query: str) -> dict[str, float]:
        assert self._connection is not None
        counts = Counter(tokenize(query))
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
            scores[str(article_id)] = scores.get(str(article_id), 0.0) + float(weight) * query_weights[str(term)]
        return scores

    @staticmethod
    def _query_variants(query: str) -> tuple[str, ...]:
        """Use correction when available, while keeping search usable without it.

        ``khmer_segmenter`` powers the optional typo-correction component. It
        is not required to calculate TF-IDF scores, so a missing installation
        must not stop a lexical search. The fallback is still normalized again
        by the shared BM25 tokenizer before lookup.
        """
        try:
            return correct_query(query).variants
        except ModuleNotFoundError as error:
            if error.name != "khmer_segmenter":
                raise
            normalized = normalize_khmer(query).replace("\n", " ").strip()
            return (normalized,) if normalized else ()

    def search(self, query: str, *, candidate_count: int = 100, top_k: int = 5) -> list[dict[str, Any]]:
        """Return the top article matches; scores are TF-IDF cosine similarities."""
        self.load()
        best_scores: dict[str, float] = {}
        for variant in self._query_variants(query):
            for article_id, score in self._score_variant(variant).items():
                best_scores[article_id] = max(best_scores.get(article_id, 0.0), score)
        limit = max(candidate_count, top_k)
        ranked = sorted(best_scores.items(), key=lambda item: item[1], reverse=True)[:limit]
        output = []
        for rank, (article_id, score) in enumerate(ranked[:top_k], start=1):
            article = self._articles.get(article_id, {})
            output.append({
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
            })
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
