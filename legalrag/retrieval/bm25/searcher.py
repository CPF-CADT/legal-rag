"""Build the BM25 index on disk and search it."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .analyzer import Analyzer
from .index import BM25, InvertedIndex

SCHEMA_VERSION = 1
INDEX_FILE = "index.json"
MANIFEST_FILE = "manifest.json"
RESULT_FIELDS = ("document_id", "article_number", "title", "chapter_number", "chapter_title",
                 "publication_date", "source_url", "pdf_url")


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _parse_articles(data: bytes) -> dict[str, dict[str, Any]]:
    """Read JSON lines keyed by article_id, which must be unique."""
    articles: dict[str, dict[str, Any]] = {}
    for line in data.decode("utf-8").split("\n"):
        if not line.strip():
            continue
        article = json.loads(line)
        article_id = str(article["article_id"])
        if article_id in articles:
            raise ValueError(f"Duplicate article_id: {article_id}")
        articles[article_id] = article
    return articles


def build_index(articles_path: Path, index_dir: Path, analyzer: Analyzer | None = None) -> dict[str, Any]:
    """Tokenize every article once and save the index and its manifest."""
    analyzer = analyzer or Analyzer()
    data = articles_path.read_bytes()
    articles = _parse_articles(data)
    index = InvertedIndex.from_tokens(
        {article_id: analyzer.analyze_document(article) for article_id, article in articles.items()}
    )
    index_path = index_dir / INDEX_FILE
    index.save(index_path)
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "document_count": index.total_documents,
        "vocabulary_size": len(index.postings),
        "average_document_length": index.average_document_length,
        "articles_sha256": _sha256(data),
        "index_sha256": _sha256(index_path.read_bytes()),
        "analyzer_config": analyzer.config(),
    }
    (index_dir / MANIFEST_FILE).write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


class BM25Searcher:
    """Load a saved index and return ranked complete articles."""

    def __init__(self, index_dir: Path, articles_path: Path, k1: float = 1.5, b: float = 0.75) -> None:
        manifest_path = index_dir / MANIFEST_FILE
        if not manifest_path.is_file():
            raise FileNotFoundError(f"No BM25 index in {index_dir}. Run the build command first.")
        self.manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if self.manifest.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("Unsupported index version. Rebuild the BM25 index.")

        data = articles_path.read_bytes()
        if _sha256(data) != self.manifest["articles_sha256"]:
            raise ValueError("Articles changed since the index was built. Rebuild the BM25 index.")
        index_path = index_dir / INDEX_FILE
        if _sha256(index_path.read_bytes()) != self.manifest["index_sha256"]:
            raise ValueError("Index file does not match its manifest. Rebuild the BM25 index.")

        self.analyzer = Analyzer.from_config(self.manifest["analyzer_config"])
        self.articles = _parse_articles(data)
        self.index = InvertedIndex.load(index_path)
        self.scorer = BM25(self.index, k1=k1, b=b)

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        if top_k < 0:
            raise ValueError("top_k must not be negative")
        tokens = self.analyzer.analyze(query)
        scores = self.scorer.scores(tokens)
        ranked = sorted(scores, key=lambda article_id: (-scores[article_id], article_id))[:top_k]
        results = []
        for rank, article_id in enumerate(ranked, start=1):
            article = self.articles[article_id]
            results.append({
                "rank": rank,
                "article_id": article_id,
                **{field: article.get(field) for field in RESULT_FIELDS},
                "article_text": article.get("text", ""),
                "score": scores[article_id],
                "matched_terms": [term for term in dict.fromkeys(tokens)
                                  if article_id in self.index.postings.get(term, {})],
            })
        return results

    def explain(self, query: str, article_id: str) -> list[dict[str, Any]]:
        """Per-term breakdown of one article's score."""
        if article_id not in self.articles:
            raise ValueError(f"Unknown article_id: {article_id}")
        return self.scorer.contributions(self.analyzer.analyze(query), article_id)
