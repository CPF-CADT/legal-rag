"""Route explicit article-number questions to keyword retrieval."""

from __future__ import annotations

import logging
import re
import time
from typing import Any

from .articles import ArticleRetriever
from .bm25 import BM25Searcher

timing_logger = logging.getLogger("uvicorn.error")

_KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")
_ARTICLE_REFERENCE = re.compile(r"(?:មាត្រា|article)\s*(?:ទី\s*)?([0-9០-៩]+)", re.IGNORECASE)


def referenced_article_number(query: str) -> str | None:
    """Return one explicitly requested article number, if present."""
    numbers = {str(int(match.translate(_KHMER_DIGITS))) for match in _ARTICLE_REFERENCE.findall(query)}
    return next(iter(numbers)) if len(numbers) == 1 else None


def _same_article_number(value: object, expected: str) -> bool:
    text = str(value or "").strip().translate(_KHMER_DIGITS)
    return text.isdecimal() and str(int(text)) == expected


class ArticleAwareRetriever:
    """Use BM25 for named articles and the configured backend otherwise."""

    def __init__(self, general: Any, bm25: BM25Searcher) -> None:
        self.general = general
        self.bm25 = bm25

    def load(self) -> None:
        self.general.load()
        self.bm25.load()

    def search(
        self, query: str, *, candidate_count: int = 50, top_k: int = 5,
        include_superseded: bool = False,
    ) -> list[dict[str, Any]]:
        started = time.perf_counter()
        number = referenced_article_number(query)
        if number is None:
            results = self.general.search(
                query, candidate_count=candidate_count, top_k=top_k,
                include_superseded=include_superseded,
            )
            expand = getattr(self.bm25, "expand_references", None)
            if callable(expand):
                results = expand(results, include_superseded=include_superseded)
            timing_logger.info(
                "retrieval_route route=%s total_ms=%.1f results=%d",
                type(self.general).__name__, (time.perf_counter() - started) * 1000, len(results),
            )
            return results
        # BM25 finds lexical candidates; the exact number check prevents a
        # mention of another article from taking a requested article's place.
        pool = max(100, candidate_count, top_k)
        search_options = {
            "candidate_count": pool,
            "top_k": pool,
            "include_superseded": include_superseded,
        }
        expand = getattr(self.bm25, "expand_references", None)
        if callable(expand):
            search_options["include_references"] = False
        candidates = self.bm25.search(query, **search_options)
        exact = [row for row in candidates if _same_article_number(row.get("article_number"), number)]
        results = [{**row, "rank": rank} for rank, row in enumerate(exact[:top_k], start=1)]
        if callable(expand):
            results = expand(results, include_superseded=include_superseded)
        timing_logger.info(
            "retrieval_route route=BM25 article_number=%s total_ms=%.1f results=%d",
            number, (time.perf_counter() - started) * 1000, len(results),
        )
        return results

    def filter_options(self, *, include_superseded: bool = False) -> dict[str, list[str]]:
        return self.general.filter_options(include_superseded=include_superseded)

    def get_article(self, document_id: str, article_number: str):
        return self.general.get_article(document_id, article_number)

    format_context = staticmethod(ArticleRetriever.format_context)
