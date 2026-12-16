"""Shared article metadata filters for retrieval backends."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


FILTER_FIELDS = ("title", "chapter_number", "article_number")


def filter_value(filters: Any, field: str) -> str:
    if filters is None:
        return ""
    if isinstance(filters, Mapping):
        value = filters.get(field)
    else:
        value = getattr(filters, field, None)
    return str(value).strip() if value is not None else ""


def matching_article_ids(articles: Mapping[str, Mapping[str, Any]], filters: Any) -> set[str] | None:
    """Return eligible IDs, or None when no filters were requested."""
    expected = {field: filter_value(filters, field) for field in FILTER_FIELDS}
    expected = {field: value for field, value in expected.items() if value}
    if not expected:
        return None
    return {
        str(article_id)
        for article_id, article in articles.items()
        if all(str(article.get(field, "") or "").strip() == value
               for field, value in expected.items())
    }
