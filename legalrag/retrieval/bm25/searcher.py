"""Build the BM25 index on disk and search it."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .analyzer import Analyzer, fold_digits
from .index import BM25, InvertedIndex

SCHEMA_VERSION = 1
INDEX_FILE = "index.json"
MANIFEST_FILE = "manifest.json"
RESULT_FIELDS = ("document_id", "article_number", "title", "chapter_number", "chapter_title",
                 "publication_date", "source_url", "pdf_url")
LAW_ARTICLE_QUERY = re.compile(
    r"^\s*(?P<law>.+?)\s*(?:\+\s*)?(?:article\b|មាត្រា)\s*"
    r"(?P<number>[0-9០-៩]+)\s*$",
    re.IGNORECASE,
)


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

    def search(
        self,
        query: str,
        top_k: int = 5,
        candidate_ids: set[str] | None = None,
    ) -> list[dict[str, Any]]:
        if top_k < 0:
            raise ValueError("top_k must not be negative")
        routed = self._route_law_article_query(query, top_k, candidate_ids)
        if routed is not None:
            return routed
        tokens = self.analyzer.analyze(query)
        scores = self.scorer.scores(tokens, candidate_ids=candidate_ids)
        ranked = sorted(scores, key=lambda article_id: (-scores[article_id], article_id))[:top_k]
        results = []
        for rank, article_id in enumerate(ranked, start=1):
            article = self.articles[article_id]
            results.append(self._result(article_id, rank, scores[article_id], tokens))
        return results

    def _route_law_article_query(
        self,
        query: str,
        top_k: int,
        candidate_ids: set[str] | None,
    ) -> list[dict[str, Any]] | None:
        """Resolve a law title plus article number before applying BM25 ranking."""
        match = LAW_ARTICLE_QUERY.fullmatch(query)
        if match is None:
            return None
        law_tokens = set(self.analyzer.analyze(match.group("law").strip().rstrip("+ ")))
        if len(law_tokens) < 2:
            return None
        requested_number = fold_digits(match.group("number")).strip()
        candidates: list[tuple[int, str]] = []
        for article_id, article in self.articles.items():
            if candidate_ids is not None and article_id not in candidate_ids:
                continue
            number = article.get("article_number")
            if number is None or fold_digits(str(number)).strip() != requested_number:
                continue
            title_tokens = set(self.analyzer.analyze(str(article.get("title") or "")))
            if law_tokens.issubset(title_tokens):
                candidates.append((len(title_tokens), article_id))
        if not candidates:
            return None
        # Prefer the most specific title match; retain ties for laws with repeated numbers.
        best_specificity = min(specificity for specificity, _ in candidates)
        ranked = sorted(article_id for specificity, article_id in candidates
                        if specificity == best_specificity)[:top_k]
        return [self._result(article_id, rank, 0.0, (), exact_match=True)
                for rank, article_id in enumerate(ranked, start=1)]

    def _result(
        self,
        article_id: str,
        rank: int,
        score: float,
        query_tokens: tuple[str, ...] | list[str],
        *,
        exact_match: bool = False,
    ) -> dict[str, Any]:
        article = self.articles[article_id]
        result = {
            "rank": rank,
            "article_id": article_id,
            **{field: article.get(field) for field in RESULT_FIELDS},
            "article_text": article.get("text", ""),
            "score": score,
            "matched_terms": [term for term in dict.fromkeys(query_tokens)
                              if article_id in self.index.postings.get(term, {})],
        }
        if exact_match:
            result["exact_match"] = True
        return result

    def explain(self, query: str, article_id: str) -> list[dict[str, Any]]:
        """Per-term breakdown of one article's score."""
        if article_id not in self.articles:
            raise ValueError(f"Unknown article_id: {article_id}")
        return self.scorer.contributions(self.analyzer.analyze(query), article_id)
