"""Production retrieval adapter around the persisted pure-Python BM25 index."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from legalrag.retrieval.config import RetrievalConfig
from legalrag.retrieval.filtering import matching_article_ids

from .searcher import BM25Searcher


class BM25Retriever:
    """Expose the same retrieval, metadata, and article methods as DenseRetriever."""

    def __init__(
        self,
        project_root: Path,
        config: RetrievalConfig | None = None,
        *,
        articles_path: Path | None = None,
        index_dir: Path | None = None,
    ) -> None:
        self.config = config or RetrievalConfig(project_root=project_root)
        self.articles_path = articles_path or self.config.bm25_article_path
        self.index_dir = index_dir or self.config.bm25_index_dir
        self._searcher: BM25Searcher | None = None
        self._articles: dict[str, dict[str, Any]] = {}
        self._by_document: dict[str, list[dict[str, Any]]] = {}

    def load(self) -> None:
        """Load the prebuilt index and article metadata; never tokenize documents here."""
        if self._searcher is not None:
            return
        searcher = BM25Searcher(self.index_dir, self.articles_path)
        self._searcher = searcher
        self._articles = searcher.articles
        by_document: dict[str, list[dict[str, Any]]] = {}
        for article in self._articles.values():
            by_document.setdefault(str(article.get("document_id", "")), []).append(article)
        self._by_document = by_document

    def filter_options(self) -> dict[str, list[str]]:
        self.load()
        return {
            "titles": sorted({str(row.get("title", "")).strip() for row in self._articles.values()
                              if row.get("title")}),
            "chapters": sorted({str(row.get("chapter_number", "")).strip() for row in self._articles.values()
                                if row.get("chapter_number")}),
            "articles": sorted({str(row.get("article_number", "")).strip() for row in self._articles.values()
                                if row.get("article_number") is not None}),
        }

    def get_article(
        self,
        document_id: str,
        article_number: str,
    ) -> tuple[dict[str, Any], str | None, str | None] | None:
        self.load()
        siblings = self._by_document.get(document_id, [])
        for index, article in enumerate(siblings):
            if str(article.get("article_number", "")).strip() == article_number.strip():
                previous = str(siblings[index - 1].get("article_number", "")) if index else None
                following = (str(siblings[index + 1].get("article_number", ""))
                             if index + 1 < len(siblings) else None)
                return article, previous, following
        return None

    def search(
        self,
        query: str,
        *,
        candidate_count: int = 20,
        top_k: int = 5,
        filters: Any = None,
    ) -> list[dict[str, Any]]:
        if not query or not query.strip():
            raise ValueError("Query must not be empty")
        if candidate_count < 1 or top_k < 1:
            raise ValueError("candidate_count and top_k must be positive")
        self.load()
        searcher = self._searcher
        if searcher is None:
            raise RuntimeError("BM25 retriever did not finish loading")
        eligible = matching_article_ids(self._articles, filters)
        hits = searcher.search(query, top_k=top_k, candidate_ids=eligible)
        return [
            {
                **hit,
                "answer_context": hit.get("article_text", ""),
                "best_similarity": float(hit.get("score", 0.0)),
                "matched_chunks": [],
            }
            for hit in hits
        ]

    @staticmethod
    def format_context(results: list[dict[str, Any]]) -> str:
        sections = []
        for result in results:
            sections.append("\n".join((
                f"ប្រភព {result['rank']}: {result.get('title', '')}",
                f"មាត្រា: {result.get('article_number', '')}",
                str(result.get("answer_context", result.get("article_text", ""))),
            )))
        return "\n\n---\n\n".join(sections)
